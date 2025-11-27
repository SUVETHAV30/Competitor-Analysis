# visualization/visual_tree_generator.py
import json
import os
from pathlib import Path
from typing import Dict, Any, List
import webbrowser
import logging
from datetime import datetime
from collections import defaultdict
import random


class VisualBrandTreeGenerator:
    """Creates the animated visual brand tree like the Bioré example"""
    
    def __init__(self, output_dir: str = "visualization"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.logger = logging.getLogger(__name__)
        
        # Color palette for categories
        self.category_colors = [
            "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD",
            "#FF9F43", "#70A1FF", "#5F27CD", "#00D2D3", "#FF9FF3", "#54A0FF",
            "#5F27CD", "#01A3A4", "#2E86AB", "#A23B72", "#F18F01", "#C73E1D"
        ]
        
    def create_visual_brand_tree(self, brand_tree: Dict[str, Any], 
                               title: str = "Brand Tree Visualization",
                               auto_open: bool = True) -> str:
        """Create an animated visual brand tree like the Bioré example"""
        
        self.logger.info("Creating visual brand tree...")
        
        # Extract brand data from tree structure
        brand_data = self._extract_brand_data(brand_tree)
        
        # Generate HTML content
        html_content = self._generate_visual_html(brand_data, title)
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"visual_brand_tree_{timestamp}.html"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"Visual brand tree saved to: {filepath}")
        
        # Auto-open in browser
        if auto_open:
            try:
                webbrowser.open(f'file://{filepath.absolute()}')
                self.logger.info("Opening visual brand tree in browser...")
            except Exception as e:
                self.logger.warning(f"Could not open browser: {e}")
        
        return str(filepath)
    
    def _extract_brand_data(self, brand_tree: Dict[str, Any]) -> Dict[str, Any]:
        """Extract and structure data for the visual tree"""
        
        extracted_data = {}
        
        if not brand_tree.get('children'):
            return extracted_data
        
        # Process each brand
        for brand_node in brand_tree['children']:
            if brand_node.get('type') != 'brand':
                continue
                
            brand_name = brand_node['name']
            brand_categories = {}
            
            # Process categories for this brand
            for category_node in brand_node.get('children', []):
                if category_node.get('type') != 'category':
                    continue
                    
                category_name = category_node['name']
                products = []
                
                # Process products for this category
                for product_node in category_node.get('children', []):
                    if product_node.get('type') == 'product':
                        products.append(product_node['name'])
                
                if products:  # Only include categories with products
                    brand_categories[category_name] = {
                        'product_count': len(products),
                        'products': products
                    }
            
            if brand_categories:  # Only include brands with categories
                extracted_data[brand_name] = brand_categories
        
        return extracted_data
    
    def _generate_visual_html(self, brand_data: Dict[str, Any], title: str) -> str:
        """Generate the visual HTML similar to Bioré example"""
        
        # Calculate statistics
        total_categories = sum(len(brand_categories) for brand_categories in brand_data.values())
        total_products = sum(
            sum(cat_data['product_count'] for cat_data in brand_categories.values())
            for brand_categories in brand_data.values()
        )
        
        # Prepare JavaScript data
        js_data = {}
        color_index = 0
        
        for brand_name, categories in brand_data.items():
            js_data[brand_name] = {}
            for category_name, category_info in categories.items():
                js_data[brand_name][category_name] = {
                    "product_count": category_info['product_count'],
                    "color": self.category_colors[color_index % len(self.category_colors)],
                    "level_3": category_info['products']
                }
                color_index += 1
        
        # Generate legend HTML
        legend_html = ""
        color_index = 0
        for brand_name, categories in brand_data.items():
            for category_name, category_info in categories.items():
                color = self.category_colors[color_index % len(self.category_colors)]
                legend_html += f'''
                <div class="legend-item">
                    <div class="legend-color" style="background: {color};"></div>
                    <span>{category_name} ({category_info['product_count']})</span>
                </div>
                '''
                color_index += 1
        
        return f'''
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
            overflow-x: auto;
            color: #333;
        }}

        .tree-container {{
            width: 100%;
            min-width: 1800px;
            height: 100vh;
            position: relative;
            padding: 40px;
        }}

        .tree-node {{
            position: absolute;
            background: white;
            border-radius: 15px;
            padding: 15px 20px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            cursor: pointer;
            transition: all 0.3s ease;
            border: 3px solid;
            text-align: center;
            min-width: 120px;
        }}

        .tree-node:hover {{
            transform: scale(1.05);
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.2);
        }}

        .root-node {{
            border-color: #6C5CE7;
            background: linear-gradient(135deg, #6C5CE7, #A29BFE);
            color: white;
            font-size: 28px;
            font-weight: bold;
            padding: 25px 40px;
            top: 50px;
            left: 50%;
            transform: translateX(-50%);
            min-width: 200px;
        }}

        .brand-node {{
            border-color: #6C5CE7;
            background: linear-gradient(135deg, #6C5CE7, #A29BFE);
            color: white;
            font-size: 24px;
            font-weight: bold;
            padding: 20px 30px;
            top: 150px;
            min-width: 180px;
        }}

        .category-node {{
            font-size: 16px;
            font-weight: 600;
            top: 300px;
            min-width: 160px;
            padding: 20px 25px;
        }}

        .product-node {{
            font-size: 12px;
            font-weight: 500;
            top: 500px;
            min-width: 140px;
            padding: 12px 15px;
            line-height: 1.3;
        }}

        .tree-line {{
            position: absolute;
            background: #333;
            z-index: 1;
        }}

        .vertical-line {{
            width: 3px;
            border-radius: 2px;
        }}

        .horizontal-line {{
            height: 3px;
            border-radius: 2px;
        }}

        .stats-panel {{
            position: fixed;
            top: 20px;
            right: 20px;
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            backdrop-filter: blur(10px);
            z-index: 1000;
        }}

        .stat-item {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 10px;
            font-weight: 600;
        }}

        .stat-value {{
            color: #6C5CE7;
        }}

        .legend {{
            position: fixed;
            bottom: 20px;
            left: 20px;
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            backdrop-filter: blur(10px);
            z-index: 1000;
            max-height: 60vh;
            overflow-y: auto;
        }}

        .legend-title {{
            font-weight: bold;
            margin-bottom: 15px;
            color: #333;
        }}

        .legend-item {{
            display: flex;
            align-items: center;
            margin-bottom: 8px;
        }}

        .legend-color {{
            width: 20px;
            height: 20px;
            border-radius: 50%;
            margin-right: 10px;
        }}

        .zoom-controls {{
            position: fixed;
            top: 20px;
            left: 20px;
            z-index: 1000;
        }}

        .zoom-btn {{
            background: rgba(255, 255, 255, 0.9);
            border: none;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            margin: 5px;
            cursor: pointer;
            font-size: 20px;
            font-weight: bold;
            transition: all 0.3s ease;
        }}

        .zoom-btn:hover {{
            background: white;
            transform: scale(1.1);
        }}

        .fade-in {{
            animation: fadeIn 0.8s ease-in-out forwards;
            opacity: 0;
        }}

        @keyframes fadeIn {{
            to {{ opacity: 1; }}
        }}

        .tree-node.animate {{
            animation: slideIn 0.6s ease-out forwards;
            opacity: 0;
            transform: translateY(30px) scale(0.8);
        }}

        @keyframes slideIn {{
            to {{
                opacity: 1;
                transform: translateY(0) scale(1);
            }}
        }}

        .info-tooltip {{
            position: fixed;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            padding: 8px 12px;
            border-radius: 8px;
            font-size: 12px;
            pointer-events: none;
            z-index: 2000;
            opacity: 0;
            transition: opacity 0.3s;
        }}

        @media (max-width: 768px) {{
            .tree-container {{
                min-width: 1200px;
            }}
            
            .root-node, .brand-node {{
                font-size: 20px;
                padding: 20px 30px;
            }}
            
            .category-node {{
                font-size: 14px;
                min-width: 140px;
            }}
            
            .product-node {{
                font-size: 11px;
                min-width: 120px;
            }}
        }}
    </style>
</head>
<body>
    <div class="zoom-controls">
        <button class="zoom-btn" onclick="zoomIn()">+</button>
        <button class="zoom-btn" onclick="zoomOut()">−</button>
        <button class="zoom-btn" onclick="resetZoom()" style="font-size: 16px;">⌂</button>
    </div>

    <div class="stats-panel fade-in">
        <div class="stat-item">
            <span>Total Brands:</span>
            <span class="stat-value">{len(brand_data)}</span>
        </div>
        <div class="stat-item">
            <span>Total Categories:</span>
            <span class="stat-value">{total_categories}</span>
        </div>
        <div class="stat-item">
            <span>Total Products:</span>
            <span class="stat-value">{total_products}</span>
        </div>
    </div>

    <div class="legend fade-in">
        <div class="legend-title">Categories</div>
        {legend_html}
    </div>

    <div class="tree-container" id="treeContainer">
        <!-- Tree will be generated here -->
    </div>

    <div class="info-tooltip" id="tooltip"></div>

    <script>
        const brandData = {json.dumps(js_data, indent=2)};
        
        let currentZoom = 1;

        function createTreeStructure() {{
            const container = document.getElementById('treeContainer');
            const containerWidth = container.offsetWidth;
            
            const brands = Object.keys(brandData);
            let animationDelay = 0.2;
            
            if (brands.length === 1) {{
                // Single brand layout (like Bioré)
                const brandName = brands[0];
                const brandCategories = brandData[brandName];
                
                // Create root node (brand name)
                const rootNode = document.createElement('div');
                rootNode.className = 'tree-node root-node animate';
                rootNode.textContent = brandName;
                rootNode.style.animationDelay = '0s';
                container.appendChild(rootNode);

                // Calculate positions for categories
                const categories = Object.keys(brandCategories);
                const categorySpacing = (containerWidth - 200) / categories.length;

                categories.forEach((categoryName, categoryIndex) => {{
                    const categoryData = brandCategories[categoryName];
                    const categorySlug = categoryName.toLowerCase().replace(/\\s+/g, '-').replace(/&/g, '').replace(/[^a-z0-9-]/g, '');
                    
                    // Create category node
                    const categoryNode = document.createElement('div');
                    categoryNode.className = `tree-node category-node animate`;
                    categoryNode.textContent = categoryName;
                    categoryNode.style.left = `${{100 + categoryIndex * categorySpacing}}px`;
                    categoryNode.style.animationDelay = `${{animationDelay}}s`;
                    categoryNode.style.borderColor = categoryData.color;
                    categoryNode.style.background = `linear-gradient(135deg, ${{categoryData.color}}, ${{categoryData.color}}CC)`;
                    categoryNode.style.color = 'white';
                    container.appendChild(categoryNode);

                    // Create lines
                    createConnectorLines(container, containerWidth, categoryIndex, categorySpacing, categories.length);

                    animationDelay += 0.1;

                    // Create product nodes
                    const products = categoryData.level_3;
                    const productSpacing = Math.min(categorySpacing / Math.max(products.length, 1), 200);

                    products.forEach((productName, productIndex) => {{
                        const productNode = document.createElement('div');
                        productNode.className = `tree-node product-node animate`;
                        productNode.textContent = productName;
                        
                        const productLeft = 100 + categoryIndex * categorySpacing - (products.length - 1) * productSpacing / 2 + productIndex * productSpacing;
                        productNode.style.left = `${{productLeft}}px`;
                        productNode.style.animationDelay = `${{animationDelay}}s`;
                        productNode.style.borderColor = categoryData.color;
                        productNode.style.background = `${{categoryData.color}}15`;
                        container.appendChild(productNode);

                        // Create product connector lines
                        createProductLines(container, categoryIndex, categorySpacing, productLeft, products.length > 1);

                        animationDelay += 0.05;
                    }});
                }});
            }} else {{
                // Multiple brands layout
                createMultiBrandLayout(container, containerWidth, brands, animationDelay);
            }}
        }}

        function createConnectorLines(container, containerWidth, categoryIndex, categorySpacing, totalCategories) {{
            // Main vertical line from root
            const rootToCategoryLine = document.createElement('div');
            rootToCategoryLine.className = 'tree-line vertical-line';
            rootToCategoryLine.style.left = `${{containerWidth/2 - 1.5}}px`;
            rootToCategoryLine.style.top = '125px';
            rootToCategoryLine.style.height = '125px';
            container.appendChild(rootToCategoryLine);

            // Horizontal line to categories
            const horizontalLine = document.createElement('div');
            horizontalLine.className = 'tree-line horizontal-line';
            const categoryCenter = 100 + categoryIndex * categorySpacing + 80;
            const rootCenter = containerWidth / 2;
            horizontalLine.style.left = `${{Math.min(rootCenter, categoryCenter)}}px`;
            horizontalLine.style.top = '187.5px';
            horizontalLine.style.width = `${{Math.abs(rootCenter - categoryCenter)}}px`;
            container.appendChild(horizontalLine);

            // Vertical line to category
            const categoryLine = document.createElement('div');
            categoryLine.className = 'tree-line vertical-line';
            categoryLine.style.left = `${{categoryCenter - 1.5}}px`;
            categoryLine.style.top = '187.5px';
            categoryLine.style.height = '112.5px';
            container.appendChild(categoryLine);
        }}

        function createProductLines(container, categoryIndex, categorySpacing, productLeft, hasMultipleProducts) {{
            const categoryCenter = 100 + categoryIndex * categorySpacing + 80;
            
            // Vertical line from category level
            const categoryToProductLine = document.createElement('div');
            categoryToProductLine.className = 'tree-line vertical-line';
            categoryToProductLine.style.left = `${{categoryCenter - 1.5}}px`;
            categoryToProductLine.style.top = '370px';
            categoryToProductLine.style.height = '130px';
            container.appendChild(categoryToProductLine);

            // Horizontal line to product (if multiple products)
            if (hasMultipleProducts) {{
                const productHorizontalLine = document.createElement('div');
                productHorizontalLine.className = 'tree-line horizontal-line';
                productHorizontalLine.style.left = `${{Math.min(categoryCenter, productLeft + 70)}}px`;
                productHorizontalLine.style.top = '437.5px';
                productHorizontalLine.style.width = `${{Math.abs(categoryCenter - (productLeft + 70))}}px`;
                container.appendChild(productHorizontalLine);
            }}

            // Vertical line to product
            const productLine = document.createElement('div');
            productLine.className = 'tree-line vertical-line';
            productLine.style.left = `${{productLeft + 68}}px`;
            productLine.style.top = '437.5px';
            productLine.style.height = '62.5px';
            container.appendChild(productLine);
        }}

        function createMultiBrandLayout(container, containerWidth, brands, animationDelay) {{
            // Multi-brand tree structure
            const rootNode = document.createElement('div');
            rootNode.className = 'tree-node root-node animate';
            rootNode.textContent = 'Brand Portfolio';
            rootNode.style.animationDelay = '0s';
            container.appendChild(rootNode);

            const brandSpacing = (containerWidth - 200) / brands.length;

            brands.forEach((brandName, brandIndex) => {{
                // Create brand node
                const brandNode = document.createElement('div');
                brandNode.className = 'tree-node brand-node animate';
                brandNode.textContent = brandName;
                brandNode.style.left = `${{100 + brandIndex * brandSpacing}}px`;
                brandNode.style.animationDelay = `${{animationDelay}}s`;
                container.appendChild(brandNode);

                animationDelay += 0.1;

                const categories = Object.keys(brandData[brandName]);
                const categorySpacing = brandSpacing / Math.max(categories.length, 1);

                categories.forEach((categoryName, categoryIndex) => {{
                    const categoryData = brandData[brandName][categoryName];
                    
                    const categoryNode = document.createElement('div');
                    categoryNode.className = 'tree-node category-node animate';
                    categoryNode.textContent = categoryName;
                    categoryNode.style.left = `${{100 + brandIndex * brandSpacing - (categories.length - 1) * categorySpacing / 2 + categoryIndex * categorySpacing}}px`;
                    categoryNode.style.animationDelay = `${{animationDelay}}s`;
                    categoryNode.style.borderColor = categoryData.color;
                    categoryNode.style.background = `linear-gradient(135deg, ${{categoryData.color}}, ${{categoryData.color}}CC)`;
                    categoryNode.style.color = 'white';
                    container.appendChild(categoryNode);

                    animationDelay += 0.05;
                }});
            }});
        }}

        function zoomIn() {{
            currentZoom = Math.min(currentZoom * 1.2, 3);
            applyZoom();
        }}

        function zoomOut() {{
            currentZoom = Math.max(currentZoom * 0.8, 0.5);
            applyZoom();
        }}

        function resetZoom() {{
            currentZoom = 1;
            applyZoom();
        }}

        function applyZoom() {{
            const container = document.getElementById('treeContainer');
            container.style.transform = `scale(${{currentZoom}})`;
            container.style.transformOrigin = 'center top';
        }}

        // Initialize the tree
        document.addEventListener('DOMContentLoaded', () => {{
            createTreeStructure();
            
            // Add click interactions
            document.addEventListener('click', (e) => {{
                if (e.target.classList.contains('tree-node')) {{
                    e.target.style.transform = 'scale(1.15)';
                    setTimeout(() => {{
                        e.target.style.transform = '';
                    }}, 300);
                }}
            }});

            // Add tooltip functionality
            const tooltip = document.getElementById('tooltip');
            document.addEventListener('mouseover', (e) => {{
                if (e.target.classList.contains('tree-node')) {{
                    const nodeType = e.target.classList.contains('product-node') ? 'Product' : 
                                   e.target.classList.contains('category-node') ? 'Category' : 'Brand';
                    tooltip.textContent = `${{nodeType}}: ${{e.target.textContent}}`;
                    tooltip.style.opacity = '1';
                }}
            }});

            document.addEventListener('mousemove', (e) => {{
                tooltip.style.left = e.pageX + 10 + 'px';
                tooltip.style.top = e.pageY + 10 + 'px';
            }});

            document.addEventListener('mouseout', (e) => {{
                if (e.target.classList.contains('tree-node')) {{
                    tooltip.style.opacity = '0';
                }}
            }});
        }});
    </script>
</body>
</html>
'''

# Updated orchestrator integration
class BrandTreeOrchestrator:
    """Main orchestrator with visual brand tree generation"""
    
    def __init__(self, storage_dir: str = "data", log_level: str = "INFO"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        
        # Setup logging
        self._setup_logging(log_level)
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("Initializing BrandTreeOrchestrator")
        self.logger.debug(f"Storage directory: {self.storage_dir}")
        
        # Initialize components
        from crawler.crawl_worker import CrawlWorker
        from extractor.extractor import ProductExtractor
        from images.image_utils import ImageProcessor
        from storage.local_store import LocalStorage
        from clustering.cluster_and_label import BrandTreeBuilder
        
        self.crawler = None
        self.extractor = ProductExtractor()
        self.image_processor = ImageProcessor(str(self.storage_dir / "images"))
        self.storage = LocalStorage(str(self.storage_dir / "brand_tree.db"))
        self.tree_builder = BrandTreeBuilder()
        
        # Initialize visual tree generator
        self.visual_generator = VisualBrandTreeGenerator(str(self.storage_dir / "visualization"))
        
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
        """Setup logging configuration"""
        import sys
        
        logs_dir = self.storage_dir / "logs"
        logs_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = logs_dir / f"brand_tree_pipeline_{timestamp}.log"
        
        log_format = logging.Formatter(
            '%(asctime)s | %(name)s | %(levelname)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, log_level.upper()))
        root_logger.handlers.clear()
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(log_format)
        root_logger.addHandler(file_handler)
        
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        console_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        print(f"📝 Logging configured. Log file: {log_file}")
    
    async def create_visual_brand_tree(self, seed_url: str, max_pages: int = 100):
        """Run pipeline and create visual brand tree"""
        
        self.logger.info(