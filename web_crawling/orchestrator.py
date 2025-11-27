# orchestrator.py
import asyncio
import logging
import sys
import os
from pathlib import Path
from typing import List, Dict, Any
import json
from datetime import datetime

from crawler.crawl_worker import CrawlWorker
from extractor.extractor import ProductExtractor
from images.image_utils import ImageProcessor
from storage.local_store import LocalStorage
from clustering.cluster_and_label import BrandTreeBuilder
from llm_refiner import BrandTreeLLMRefiner


class BrandTreeVisualizer:
    """Creates interactive visualizations for brand trees"""
    
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.logger = logging.getLogger(__name__)
        
    def create_interactive_tree(self, brand_tree: Dict[str, Any], 
                              title: str = "Brand Tree Visualization",
                              auto_open: bool = True) -> str:
        """Create an interactive HTML visualization of the brand tree"""
        
        import webbrowser
        
        self.logger.info("Creating interactive brand tree visualization...")
        
        # Generate HTML content
        html_content = self._generate_html_template(brand_tree, title)
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"brand_tree_{timestamp}.html"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"Interactive visualization saved to: {filepath}")
        
        # Auto-open in browser
        if auto_open:
            try:
                webbrowser.open(f'file://{filepath.absolute()}')
                self.logger.info("Opening visualization in browser...")
            except Exception as e:
                self.logger.warning(f"Could not open browser: {e}")
        
        return str(filepath)
    
    def create_ascii_tree(self, brand_tree: Dict[str, Any]) -> str:
        """Create ASCII text representation of the tree"""
        
        def render_node(node, prefix="", is_last=True):
            lines = []
            
            # Node symbols
            symbols = {
                'root': "🌳",
                'brand': "🏷️ ",
                'category': "📁",
                'product': "📦"
            }
            
            # Current node
            symbol = symbols.get(node.get('type', ''), "📄")
            connector = "└── " if is_last else "├── "
            
            if node.get('type') == 'root':
                lines.append(f"{symbol} {node['name']}")
                lines.append(f"   Total: {node.get('product_count', 0)} products")
                lines.append("   " + "─" * 40)
            else:
                name = node['name']
                count_info = f" ({node.get('product_count', 0)} products)" if node.get('product_count', 0) > 0 else ""
                
                # Add price info for products
                price_info = ""
                if node.get('type') == 'product' and node.get('data', {}).get('price'):
                    price_info = f" - ${node['data']['price']}"
                elif node.get('type') == 'category' and node.get('data', {}).get('avg_price'):
                    price_info = f" - Avg: ${node['data']['avg_price']:.2f}"
                
                lines.append(f"{prefix}{connector}{symbol} {name}{count_info}{price_info}")
            
            # Children
            children = node.get('children', [])
            for i, child in enumerate(children):
                is_child_last = (i == len(children) - 1)
                child_prefix = prefix + ("    " if is_last else "│   ")
                lines.extend(render_node(child, child_prefix, is_child_last))
            
            return lines
        
        tree_lines = render_node(brand_tree)
        return "\n".join(tree_lines)
    
    def _generate_html_template(self, brand_tree: Dict[str, Any], title: str) -> str:
        """Generate complete HTML template with embedded JavaScript"""
        
        # Convert tree data to JSON for JavaScript
        tree_json = json.dumps(brand_tree, indent=2, ensure_ascii=False)
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #2c3e50, #3498db);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        
        .header p {{
            opacity: 0.9;
            font-size: 1.1em;
        }}
        
        .stats-bar {{
            display: flex;
            justify-content: space-around;
            background: #f8f9fa;
            padding: 20px;
            border-bottom: 1px solid #e9ecef;
        }}
        
        .stat {{
            text-align: center;
        }}
        
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            color: #2c3e50;
        }}
        
        .stat-label {{
            color: #6c757d;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .controls {{
            padding: 20px;
            background: #f8f9fa;
            border-bottom: 1px solid #e9ecef;
        }}
        
        .search-box {{
            width: 100%;
            padding: 15px;
            border: 2px solid #e9ecef;
            border-radius: 10px;
            font-size: 16px;
            transition: border-color 0.3s;
        }}
        
        .search-box:focus {{
            outline: none;
            border-color: #3498db;
        }}
        
        .tree-container {{
            padding: 30px;
            background: white;
            max-height: 800px;
            overflow-y: auto;
        }}
        
        .tree-node {{
            margin: 5px 0;
            transition: all 0.3s ease;
        }}
        
        .node-content {{
            display: flex;
            align-items: center;
            padding: 12px 15px;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s ease;
            border-left: 4px solid transparent;
        }}
        
        .node-content:hover {{
            background: #f8f9fa;
            transform: translateX(5px);
        }}
        
        .node-content.brand {{
            background: linear-gradient(135deg, #e3f2fd, #bbdefb);
            border-left-color: #2196f3;
            font-weight: 600;
            font-size: 1.1em;
        }}
        
        .node-content.category {{
            background: linear-gradient(135deg, #e8f5e8, #c8e6c8);
            border-left-color: #4caf50;
            font-weight: 500;
            margin-left: 20px;
        }}
        
        .node-content.product {{
            background: linear-gradient(135deg, #f3e5f5, #e1bee7);
            border-left-color: #9c27b0;
            margin-left: 40px;
        }}
        
        .node-icon {{
            margin-right: 10px;
            font-size: 1.2em;
        }}
        
        .node-name {{
            flex: 1;
            font-weight: inherit;
        }}
        
        .node-info {{
            display: flex;
            gap: 10px;
            align-items: center;
        }}
        
        .product-count {{
            background: #6c757d;
            color: white;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 0.8em;
            font-weight: 500;
        }}
        
        .price-tag {{
            background: #28a745;
            color: white;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 0.8em;
            font-weight: 500;
        }}
        
        .expand-btn {{
            background: none;
            border: none;
            font-size: 1.2em;
            cursor: pointer;
            padding: 5px;
            border-radius: 50%;
            transition: background 0.3s;
            margin-right: 5px;
        }}
        
        .expand-btn:hover {{
            background: rgba(0,0,0,0.1);
        }}
        
        .children {{
            overflow: hidden;
            transition: max-height 0.3s ease-out;
        }}
        
        .children.collapsed {{
            max-height: 0;
        }}
        
        .children.expanded {{
            max-height: 2000px;
        }}
        
        .no-results {{
            text-align: center;
            padding: 50px;
            color: #6c757d;
            font-style: italic;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{title}</h1>
            <p>Interactive Brand Hierarchy from Crawled Data</p>
        </div>
        
        <div class="stats-bar" id="statsBar">
            <div class="stat">
                <div class="stat-number" id="totalBrands">0</div>
                <div class="stat-label">Brands</div>
            </div>
            <div class="stat">
                <div class="stat-number" id="totalCategories">0</div>
                <div class="stat-label">Categories</div>
            </div>
            <div class="stat">
                <div class="stat-number" id="totalProducts">0</div>
                <div class="stat-label">Products</div>
            </div>
        </div>
        
        <div class="controls">
            <input 
                type="text" 
                class="search-box" 
                id="searchBox"
                placeholder="Search brands, categories, or products..."
            />
        </div>
        
        <div class="tree-container" id="treeContainer">
            <!-- Tree will be populated by JavaScript -->
        </div>
    </div>

    <script>
        // Brand tree data
        const brandTreeData = {tree_json};
        
        // Global state
        let expandedNodes = new Set();
        let searchTerm = '';
        
        // Initialize the visualization
        document.addEventListener('DOMContentLoaded', function() {{
            initializeTree();
            setupEventListeners();
            updateStats();
        }});
        
        function initializeTree() {{
            renderTree(brandTreeData);
        }}
        
        function setupEventListeners() {{
            const searchBox = document.getElementById('searchBox');
            searchBox.addEventListener('input', function(e) {{
                searchTerm = e.target.value.toLowerCase();
                renderTree(brandTreeData);
            }});
        }}
        
        function renderTree(tree) {{
            const container = document.getElementById('treeContainer');
            container.innerHTML = '';
            
            if (!tree || !tree.children) {{
                container.innerHTML = '<div class="no-results">No data available</div>';
                return;
            }}
            
            // Filter tree based on search
            const filteredTree = searchTerm ? filterTree(tree, searchTerm) : tree;
            
            if (!filteredTree || (filteredTree.children && filteredTree.children.length === 0)) {{
                container.innerHTML = '<div class="no-results">No results found</div>';
                return;
            }}
            
            // Render children (brands)
            if (filteredTree.children) {{
                filteredTree.children.forEach(child => {{
                    container.appendChild(createTreeNode(child));
                }});
            }}
        }}
        
        function createTreeNode(node) {{
            const nodeDiv = document.createElement('div');
            nodeDiv.className = 'tree-node';
            
            const contentDiv = document.createElement('div');
            contentDiv.className = `node-content ${{node.type}}`;
            
            // Expand/collapse button
            if (node.children && node.children.length > 0) {{
                const expandBtn = document.createElement('button');
                expandBtn.className = 'expand-btn';
                expandBtn.innerHTML = expandedNodes.has(node.name) ? '▼' : '▶';
                expandBtn.onclick = (e) => {{
                    e.stopPropagation();
                    toggleNode(node.name, nodeDiv);
                }};
                contentDiv.appendChild(expandBtn);
            }} else {{
                const spacer = document.createElement('span');
                spacer.style.width = '30px';
                spacer.style.display = 'inline-block';
                contentDiv.appendChild(spacer);
            }}
            
            // Icon
            const iconSpan = document.createElement('span');
            iconSpan.className = 'node-icon';
            const icons = {{
                'brand': '🏷️',
                'category': '📁',
                'product': '📦'
            }};
            iconSpan.innerHTML = icons[node.type] || '📄';
            contentDiv.appendChild(iconSpan);
            
            // Name
            const nameSpan = document.createElement('span');
            nameSpan.className = 'node-name';
            nameSpan.textContent = node.name;
            contentDiv.appendChild(nameSpan);
            
            // Info section
            const infoDiv = document.createElement('div');
            infoDiv.className = 'node-info';
            
            // Product count
            if (node.product_count > 0) {{
                const countSpan = document.createElement('span');
                countSpan.className = 'product-count';
                countSpan.textContent = `${{node.product_count}} product${{node.product_count !== 1 ? 's' : ''}}`;
                infoDiv.appendChild(countSpan);
            }}
            
            // Price info
            if (node.type === 'product' && node.data && node.data.price) {{
                const priceSpan = document.createElement('span');
                priceSpan.className = 'price-tag';
                priceSpan.textContent = `$${{node.data.price}}`;
                infoDiv.appendChild(priceSpan);
            }} else if (node.type === 'category' && node.data && node.data.avg_price) {{
                const avgPriceSpan = document.createElement('span');
                avgPriceSpan.className = 'price-tag';
                avgPriceSpan.textContent = `Avg: $${{node.data.avg_price.toFixed(2)}}`;
                infoDiv.appendChild(avgPriceSpan);
            }}
            
            contentDiv.appendChild(infoDiv);
            nodeDiv.appendChild(contentDiv);
            
            // Children container
            if (node.children && node.children.length > 0) {{
                const childrenDiv = document.createElement('div');
                childrenDiv.className = `children ${{expandedNodes.has(node.name) ? 'expanded' : 'collapsed'}}`;
                
                node.children.forEach(child => {{
                    childrenDiv.appendChild(createTreeNode(child));
                }});
                
                nodeDiv.appendChild(childrenDiv);
            }}
            
            return nodeDiv;
        }}
        
        function toggleNode(nodeName, nodeDiv) {{
            const childrenDiv = nodeDiv.querySelector('.children');
            const expandBtn = nodeDiv.querySelector('.expand-btn');
            
            if (expandedNodes.has(nodeName)) {{
                expandedNodes.delete(nodeName);
                childrenDiv.className = 'children collapsed';
                expandBtn.innerHTML = '▶';
            }} else {{
                expandedNodes.add(nodeName);
                childrenDiv.className = 'children expanded';
                expandBtn.innerHTML = '▼';
            }}
        }}
        
        function filterTree(node, term) {{
            if (!term) return node;
            
            const matchesSearch = node.name.toLowerCase().includes(term);
            
            if (node.type === 'product') {{
                return matchesSearch ? node : null;
            }}
            
            const filteredChildren = node.children
                ?.map(child => filterTree(child, term))
                .filter(child => child !== null) || [];
            
            if (matchesSearch || filteredChildren.length > 0) {{
                return {{
                    ...node,
                    children: filteredChildren
                }};
            }}
            
            return null;
        }}
        
        function updateStats() {{
            let totalBrands = 0;
            let totalCategories = 0;
            let totalProducts = 0;
            
            if (brandTreeData && brandTreeData.children) {{
                totalBrands = brandTreeData.children.length;
                
                brandTreeData.children.forEach(brand => {{
                    if (brand.children) {{
                        totalCategories += brand.children.length;
                        brand.children.forEach(category => {{
                            if (category.children) {{
                                totalProducts += category.children.length;
                            }}
                        }});
                    }}
                }});
            }}
            
            document.getElementById('totalBrands').textContent = totalBrands;
            document.getElementById('totalCategories').textContent = totalCategories;
            document.getElementById('totalProducts').textContent = totalProducts;
        }}
        
        // Auto-expand first level on load
        setTimeout(() => {{
            if (brandTreeData && brandTreeData.children) {{
                brandTreeData.children.slice(0, 3).forEach(brand => {{
                    expandedNodes.add(brand.name);
                }});
                renderTree(brandTreeData);
            }}
        }}, 100);
    </script>
</body>
</html>
"""


class BrandTreeOrchestrator:
    """Main orchestrator that coordinates the entire pipeline"""
    
    def __init__(self, storage_dir: str = "data", log_level: str = "INFO", use_llm: bool = None):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        
        # Setup logging
        self._setup_logging(log_level)
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("Initializing BrandTreeOrchestrator")
        self.logger.debug(f"Storage directory: {self.storage_dir}")
        
        # Initialize components
        self.crawler = None
        self.extractor = ProductExtractor()
        self.image_processor = ImageProcessor(str(self.storage_dir / "images"))
        self.storage = LocalStorage(str(self.storage_dir / "brand_tree.db"))
        self.tree_builder = BrandTreeBuilder()
        
        # LLM refinement (optional)
        if use_llm is None:
            # Allow enabling via environment variable USE_LLM=true/1/yes
            env_val = (os.getenv("USE_LLM", "").strip() or "").lower()
            use_llm = env_val in {"1", "true", "yes", "y"}
        self.use_llm = use_llm
        self.llm_refiner = BrandTreeLLMRefiner(logging.getLogger(__name__)) if self.use_llm else None
        
        # Initialize visualizer
        self.visualizer = BrandTreeVisualizer(str(self.storage_dir / "visualization"))
        
        # Stats
        self.stats = {
            'pages_crawled': 0,
            'products_found': 0,
            'images_processed': 0,
            'brands_identified': 0,
            'errors': 0,
            'warnings': 0
        }
        
        self.logger.info("BrandTreeOrchestrator initialized successfully")
    
    def _setup_logging(self, log_level: str = "INFO"):
        """Setup comprehensive logging configuration"""
        # Create logs directory
        logs_dir = self.storage_dir / "logs"
        logs_dir.mkdir(exist_ok=True)
        
        # Create timestamp for log file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = logs_dir / f"brand_tree_pipeline_{timestamp}.log"
        
        # Configure logging format
        log_format = logging.Formatter(
            '%(asctime)s | %(name)s | %(levelname)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Setup root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, log_level.upper()))
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # File handler - detailed logging
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(log_format)
        root_logger.addHandler(file_handler)
        
        # Console handler - less verbose
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        console_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        print(f"📝 Logging configured. Log file: {log_file}")
    
    async def run_full_pipeline(self, seed_url: str, max_pages: int = 500) -> Dict[str, Any]:
        """Run the complete brand tree building pipeline"""
        self.logger.info("="*80)
        self.logger.info("🚀 STARTING BRAND TREE BUILDER PIPELINE")
        self.logger.info("="*80)
        self.logger.info(f"Seed URL: {seed_url}")
        self.logger.info(f"Max pages: {max_pages}")
        self.logger.info(f"Storage directory: {self.storage_dir}")
        
        pipeline_start_time = datetime.now()
        
        try:
            # Step 1: Crawl website
            self.logger.info("-" * 50)
            self.logger.info("📡 STEP 1: CRAWLING WEBSITE")
            self.logger.info("-" * 50)
            
            step1_start = datetime.now()
            self.crawler = CrawlWorker(max_pages=max_pages, max_depth=3)
            self.logger.info(f"Crawler initialized with max_pages={max_pages}, max_depth=3")
            
            pages = await self.crawler.crawl(seed_url, callback=self._process_page_callback)
            step1_duration = datetime.now() - step1_start
            
            self.stats['pages_crawled'] = len(pages)
            self.logger.info(f"✅ Crawling completed in {step1_duration}")
            self.logger.info(f"✅ Successfully crawled {len(pages)} pages")
            
            if not pages:
                self.logger.warning("No pages were crawled. Pipeline cannot continue.")
                return self._create_results_dict({}, pipeline_start_time)
            
            # Step 2: Process all crawled pages
            self.logger.info("-" * 50)
            self.logger.info("🔍 STEP 2: PROCESSING PAGES FOR PRODUCTS")
            self.logger.info("-" * 50)
            
            step2_start = datetime.now()
            await self._process_all_pages(pages)
            step2_duration = datetime.now() - step2_start
            
            self.logger.info(f"✅ Page processing completed in {step2_duration}")
            self.logger.info(f"✅ Found {self.stats['products_found']} products")
            
            if self.stats['products_found'] == 0:
                self.logger.warning("No products found. Continuing with brand tree building...")
            
            # Step 3: Build brand tree
            self.logger.info("-" * 50)
            self.logger.info("🌳 STEP 3: BUILDING BRAND TREE")
            self.logger.info("-" * 50)
            
            step3_start = datetime.now()
            products = self.storage.get_products()
            self.logger.info(f"Retrieved {len(products)} products from storage")
            
            brand_tree = self.tree_builder.build_tree(products)
            step3_duration = datetime.now() - step3_start
            
            self.stats['brands_identified'] = len(brand_tree.get('children', []))
            self.logger.info(f"✅ Brand tree building completed in {step3_duration}")
            self.logger.info(f"✅ Identified {self.stats['brands_identified']} brands")
            
            # Optional LLM refinement
            if self.use_llm and self.llm_refiner is not None:
                self.logger.info("🧠 Refining brand tree with LLM (enabled)")
                try:
                    refine_start = datetime.now()
                    refined = self.llm_refiner.refine_tree(brand_tree, products=products)
                    if isinstance(refined, dict) and refined.get('name'):
                        brand_tree = refined
                        self.logger.info(f"✅ LLM refinement completed in {datetime.now() - refine_start}")
                    else:
                        self.logger.warning("LLM refinement returned invalid structure; keeping original tree")
                except Exception as e:
                    self.logger.error(f"LLM refinement failed: {e}")
            
            # Step 4: Save results and create visualization
            self.logger.info("-" * 50)
            self.logger.info("💾 STEP 4: SAVING RESULTS & CREATING VISUALIZATION")
            self.logger.info("-" * 50)
            
            step4_start = datetime.now()
            results_files = await self._save_results_and_visualize(brand_tree, seed_url)
            step4_duration = datetime.now() - step4_start
            
            self.logger.info(f"✅ Results saving and visualization completed in {step4_duration}")
            
            # Pipeline completion
            total_duration = datetime.now() - pipeline_start_time
            self.logger.info("="*80)
            self.logger.info("🎉 PIPELINE COMPLETED SUCCESSFULLY!")
            self.logger.info("="*80)
            self.logger.info(f"Total execution time: {total_duration}")
            self._log_final_stats()
            
            # Show ASCII tree in console
            print("\n" + "="*60)
            print("🌳 BRAND TREE STRUCTURE:")
            print("="*60)
            ascii_tree = self.visualizer.create_ascii_tree(brand_tree)
            print(ascii_tree)
            print("="*60)
            
            return self._create_results_dict(brand_tree, pipeline_start_time, results_files)
            
        except Exception as e:
            self.stats['errors'] += 1
            self.logger.error(f"❌ Pipeline failed with error: {str(e)}", exc_info=True)
            raise
    
    async def _process_page_callback(self, page_data: Dict[str, Any]):
        """Callback for processing each crawled page"""
        url = page_data.get('url', 'Unknown URL')
        self.logger.debug(f"Processing page callback for: {url}")
        # This is called during crawling for real-time processing
        pass
    
    async def _process_all_pages(self, pages: List[Dict[str, Any]]):
        """Process all pages to extract products"""
        self.logger.info(f"Starting to process {len(pages)} pages")
        
        processed_count = 0
        product_pages_count = 0
        
        for i, page in enumerate(pages):
            try:
                if i % 50 == 0:
                    progress_pct = (i / len(pages)) * 100
                    self.logger.info(f"Processing page {i+1}/{len(pages)} ({progress_pct:.1f}%)")
                
                url = page.get('url', 'Unknown URL')
                html = page.get('html', '')
                
                self.logger.debug(f"Processing page: {url}")
                
                if not html:
                    self.logger.warning(f"Empty HTML content for page: {url}")
                    continue
                
                # Check if it's a product page
                is_product, confidence = self.extractor.is_product_page(html, url)
                self.logger.debug(f"Product page check - URL: {url}, Is Product: {is_product}, Confidence: {confidence}")
                
                # Store page info
                self.storage.store_page(url, html, is_product, confidence)
                processed_count += 1
                
                if is_product and confidence > 0.5:
                    product_pages_count += 1
                    self.logger.info(f"Found product page: {url} (confidence: {confidence:.2f})")
                    
                    # Extract product data
                    product_data = self.extractor.extract_product_data(html, url)
                    product_data['confidence'] = confidence
                    
                    self.logger.debug(f"Extracted product data: {product_data.get('name', 'Unknown')} - {product_data.get('brand', 'Unknown Brand')}")
                    
                    # Store product
                    product_id = self.storage.store_product(product_data)
                    self.stats['products_found'] += 1
                    
                    # Process images
                    if product_data.get('images'):
                        self.logger.debug(f"Processing {len(product_data['images'])} images for product {product_id}")
                        await self._process_product_images(product_id, product_data['images'])
                    else:
                        self.logger.debug(f"No images found for product {product_id}")
                
            except Exception as e:
                self.stats['errors'] += 1
                self.logger.error(f"Error processing page {url}: {str(e)}", exc_info=True)
                continue
        
        self.logger.info(f"Page processing summary:")
        self.logger.info(f"  - Total pages processed: {processed_count}")
        self.logger.info(f"  - Product pages found: {product_pages_count}")
        self.logger.info(f"  - Products extracted: {self.stats['products_found']}")
    
    async def _process_product_images(self, product_id: str, images: List[Dict[str, Any]]):
        """Process images for a product"""
        self.logger.debug(f"Processing images for product {product_id}")
        
        processed_images = 0
        for i, img_data in enumerate(images[:5]):  # Limit to first 5 images
            img_url = img_data.get('url')
            if not img_url:
                self.logger.debug(f"Skipping image {i+1} - no URL provided")
                continue
            
            try:
                self.logger.debug(f"Downloading and processing image: {img_url}")
                processed_img = self.image_processor.download_and_process(
                    img_url, img_data.get('alt')
                )
                
                if processed_img:
                    processed_img['is_primary'] = img_data.get('is_primary', False)
                    self.storage.store_image(product_id, processed_img)
                    self.stats['images_processed'] += 1
                    processed_images += 1
                    self.logger.debug(f"Successfully processed image: {img_url}")
                else:
                    self.logger.warning(f"Failed to process image: {img_url}")
                    
            except Exception as e:
                self.stats['errors'] += 1
                self.logger.error(f"Error processing image {img_url}: {str(e)}")
                continue
        
        self.logger.debug(f"Processed {processed_images} images for product {product_id}")
    
    async def _save_results_and_visualize(self, brand_tree: Dict[str, Any], seed_url: str) -> Dict[str, str]:
        """Save results and create visualizations"""
        results_files = {}
        
        try:
            # Save JSON
            results_path = self.storage_dir / "brand_tree.json"
            with open(results_path, 'w', encoding='utf-8') as f:
                json.dump(brand_tree, f, indent=2, ensure_ascii=False)
            results_files['json'] = str(results_path)
            self.logger.info(f"✅ JSON results saved to {results_path}")
            
            # Save CSV
            csv_path = self.storage_dir / "brand_tree.csv"
            with open(csv_path, 'w', encoding='utf-8') as f:
                f.write(self.tree_builder.export_tree(brand_tree, format='csv'))
            results_files['csv'] = str(csv_path)
            self.logger.info(f"✅ CSV export saved to {csv_path}")
            
            results_files['database'] = str(self.storage.db_path)
            self.logger.info(f"✅ Database available at {self.storage.db_path}")
            
            # Create interactive visualization
            domain_name = seed_url.replace('https://', '').replace('http://', '').split('/')[0]
            viz_title = f"Brand Tree - {domain_name}"
            
            html_path = self.visualizer.create_interactive_tree(
                brand_tree, 
                title=viz_title,
                auto_open=True
            )
            results_files['visualization'] = html_path
            self.logger.info(f"✅ Interactive visualization created: {html_path}")
            
            # Save ASCII tree to file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            ascii_path = self.storage_dir / "visualization" / f"brand_tree_ascii_{timestamp}.txt"
            ascii_tree = self.visualizer.create_ascii_tree(brand_tree)
            
            with open(ascii_path, 'w', encoding='utf-8') as f:
                f.write(ascii_tree)
            results_files['ascii_tree'] = str(ascii_path)
            self.logger.info(f"✅ ASCII tree saved to {ascii_path}")
            
        except Exception as e:
            self.stats['errors'] += 1
            self.logger.error(f"Error saving results: {str(e)}", exc_info=True)
            raise
        
        return results_files
    
    def _create_results_dict(self, brand_tree: Dict[str, Any], start_time: datetime, 
                           results_files: Dict[str, str] = None) -> Dict[str, Any]:
        """Create the final results dictionary"""
        duration = datetime.now() - start_time
        
        return {
            'brand_tree': brand_tree,
            'stats': self.stats,
            'execution_time': str(duration),
            'files': results_files or {}
        }
    
    def _log_final_stats(self):
        """Log final statistics"""
        self.logger.info("📊 FINAL STATISTICS:")
        self.logger.info(f"  Pages crawled: {self.stats['pages_crawled']}")
        self.logger.info(f"  Products found: {self.stats['products_found']}")
        self.logger.info(f"  Images processed: {self.stats['images_processed']}")
        self.logger.info(f"  Brands identified: {self.stats['brands_identified']}")
        self.logger.info(f"  Errors encountered: {self.stats['errors']}")
        self.logger.info(f"  Warnings: {self.stats['warnings']}")


# Main execution script
async def main():
    """Main execution function"""
    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py <website_url> [max_pages] [log_level]")
        print("Example: python orchestrator.py https://example-store.com 200 DEBUG")
        print("Log levels: DEBUG, INFO, WARNING, ERROR")
        print("")
        print("After running, you'll get:")
        print("  📊 Interactive HTML visualization (auto-opens in browser)")
        print("  🌳 ASCII tree in console and saved to file")
        print("  📄 JSON and CSV exports")
        print("  📝 Detailed logs for debugging")
        return
    
    seed_url = sys.argv[1]
    max_pages = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    log_level = sys.argv[3] if len(sys.argv) > 3 else "INFO"
    
    try:
        orchestrator = BrandTreeOrchestrator(log_level=log_level)
        results = await orchestrator.run_full_pipeline(seed_url, max_pages)
        
        print("\n🎉 Pipeline completed successfully!")
        print("\n📁 Results saved to 'data' directory:")
        print(f"   📊 Interactive visualization: {results['files'].get('visualization', 'N/A')}")
        print(f"   🌳 ASCII tree: {results['files'].get('ascii_tree', 'N/A')}")
        print(f"   📄 JSON data: {results['files'].get('json', 'N/A')}")
        print(f"   📊 CSV export: {results['files'].get('csv', 'N/A')}")
        print(f"   🗃️  Database: {results['files'].get('database', 'N/A')}")
        print("📝 Check 'data/logs' for detailed execution logs.")
        
        # Summary statistics
        stats = results['stats']
        print(f"\n📈 Summary Statistics:")
        print(f"   • {stats['pages_crawled']} pages crawled")
        print(f"   • {stats['products_found']} products found")
        print(f"   • {stats['brands_identified']} brands identified")
        print(f"   • {stats['images_processed']} images processed")
        print(f"   • Execution time: {results['execution_time']}")
        
        if stats['brands_identified'] > 0:
            print(f"\n🌐 Your brand tree visualization is now open in your browser!")
            print(f"   You can explore {stats['brands_identified']} brands and their product hierarchies.")
        else:
            print(f"\n⚠️  No brands were identified. Check if the website contains product pages.")
        
    except KeyboardInterrupt:
        print("\n⚠️  Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Pipeline execution failed: {str(e)}", exc_info=True)
        print(f"\n❌ Pipeline failed: {str(e)}")
        print("📝 Check the logs in 'data/logs' for detailed error information")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())