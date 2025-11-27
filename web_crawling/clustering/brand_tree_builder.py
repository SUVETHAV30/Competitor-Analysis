import logging
from typing import List, Dict, Any, Set, Optional
from collections import defaultdict, Counter
import re
from dataclasses import dataclass
from difflib import SequenceMatcher
import json


@dataclass
class Product:
    """Product data structure"""
    id: str
    name: str
    brand: str
    category: str
    price: Optional[float]
    url: str
    description: str
    images: List[str]
    confidence: float
    raw_data: Dict[str, Any]


@dataclass
class TreeNode:
    """Tree node structure for brand hierarchy"""
    name: str
    type: str  # 'root', 'brand', 'category', 'product'
    children: List['TreeNode']
    data: Dict[str, Any]
    product_count: int = 0


class BrandTreeBuilder:
    """Builds hierarchical brand trees from product data"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Category classification patterns
        self.category_patterns = {
            'Electronics': [
                'phone', 'smartphone', 'laptop', 'computer', 'tablet', 'headphones',
                'earbuds', 'speaker', 'tv', 'television', 'monitor', 'camera',
                'gaming', 'console', 'accessories', 'charger', 'cable'
            ],
            'Clothing & Fashion': [
                'shirt', 'dress', 'pants', 'jeans', 'jacket', 'coat', 'sweater',
                'shoes', 'sneakers', 'boots', 'sandals', 'bag', 'purse', 'wallet',
                'watch', 'jewelry', 'hat', 'cap', 'scarf', 'gloves'
            ],
            'Home & Garden': [
                'furniture', 'chair', 'table', 'sofa', 'bed', 'mattress',
                'decor', 'lamp', 'curtain', 'rug', 'kitchen', 'cookware',
                'appliance', 'garden', 'plant', 'tool', 'hardware'
            ],
            'Beauty & Health': [
                'skincare', 'makeup', 'cosmetics', 'perfume', 'shampoo',
                'soap', 'cream', 'lotion', 'supplement', 'vitamin',
                'health', 'fitness', 'wellness'
            ],
            'Sports & Outdoors': [
                'sports', 'fitness', 'exercise', 'gym', 'outdoor', 'camping',
                'hiking', 'running', 'cycling', 'swimming', 'yoga',
                'equipment', 'gear', 'athletic'
            ],
            'Books & Media': [
                'book', 'novel', 'magazine', 'dvd', 'cd', 'vinyl',
                'music', 'movie', 'game', 'software'
            ]
        }
        
        # Common brand name patterns to extract
        self.brand_indicators = [
            'by ', 'from ', '™', '®', ' co.', ' inc.', ' ltd.',
            ' corp.', ' company', ' brand'
        ]
    
    def build_tree(self, raw_products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Build hierarchical brand tree from raw product data"""
        self.logger.info(f"Building brand tree from {len(raw_products)} products")
        
        # Step 1: Clean and parse products
        products = self._parse_products(raw_products)
        self.logger.info(f"Parsed {len(products)} valid products")
        
        # Step 2: Extract and clean brands
        brands = self._extract_brands(products)
        self.logger.info(f"Identified {len(brands)} unique brands")
        
        # Step 3: Categorize products
        categorized_products = self._categorize_products(products)
        self.logger.info("Products categorized successfully")
        
        # Step 4: Build hierarchical structure
        tree = self._build_hierarchical_tree(categorized_products, brands)
        self.logger.info("Brand tree built successfully")
        
        return tree
    
    def _parse_products(self, raw_products: List[Dict[str, Any]]) -> List[Product]:
        """Parse raw product data into structured Product objects"""
        products = []
        
        for i, raw_product in enumerate(raw_products):
            try:
                # Extract basic fields with fallbacks
                product_id = raw_product.get('id', f"product_{i}")
                name = self._clean_text(raw_product.get('name', 'Unknown Product'))
                brand = self._extract_brand_from_product(raw_product)
                category = self._clean_text(raw_product.get('category', 'Uncategorized'))
                
                # Parse price
                price = self._parse_price(raw_product.get('price'))
                
                # Other fields
                url = raw_product.get('url', '')
                description = self._clean_text(raw_product.get('description', ''))
                images = raw_product.get('images', [])
                confidence = float(raw_product.get('confidence', 0.0))
                
                # Create product object
                product = Product(
                    id=product_id,
                    name=name,
                    brand=brand,
                    category=category,
                    price=price,
                    url=url,
                    description=description,
                    images=images,
                    confidence=confidence,
                    raw_data=raw_product
                )
                
                products.append(product)
                
            except Exception as e:
                self.logger.warning(f"Failed to parse product {i}: {str(e)}")
                continue
        
        return products
    
    def _extract_brand_from_product(self, product: Dict[str, Any]) -> str:
        """Extract brand name from product data"""
        # Try explicit brand field first
        if product.get('brand'):
            return self._clean_brand_name(product['brand'])
        
        # Try to extract from product name
        name = product.get('name', '')
        
        # Look for brand indicators in the name
        for indicator in self.brand_indicators:
            if indicator in name.lower():
                parts = name.lower().split(indicator)
                if len(parts) > 1:
                    brand = parts[0].strip()
                    return self._clean_brand_name(brand)
        
        # Try to extract from URL
        url = product.get('url', '')
        if url:
            brand_from_url = self._extract_brand_from_url(url)
            if brand_from_url:
                return brand_from_url
        
        # Try first word of product name as brand
        if name:
            first_word = name.split()[0]
            if len(first_word) > 2:  # Avoid single letters
                return self._clean_brand_name(first_word)
        
        return "Unknown Brand"
    
    def _extract_brand_from_url(self, url: str) -> Optional[str]:
        """Extract potential brand name from URL"""
        try:
            # Remove protocol and www
            clean_url = re.sub(r'https?://(www\.)?', '', url)
            
            # Get domain name
            domain = clean_url.split('/')[0].split('.')[0]
            
            # Clean and capitalize
            if len(domain) > 2:
                return domain.capitalize()
                
        except Exception:
            pass
        
        return None
    
    def _clean_brand_name(self, brand: str) -> str:
        """Clean and normalize brand names"""
        if not brand:
            return "Unknown Brand"
        
        # Remove common suffixes
        suffixes = ['inc', 'ltd', 'corp', 'co', 'company', 'brand', '™', '®']
        cleaned = brand.strip()
        
        for suffix in suffixes:
            cleaned = re.sub(f'\\b{suffix}\\b', '', cleaned, flags=re.IGNORECASE)
        
        # Clean up whitespace and capitalize
        cleaned = ' '.join(cleaned.split()).title()
        
        return cleaned if cleaned else "Unknown Brand"
    
    def _extract_brands(self, products: List[Product]) -> Dict[str, int]:
        """Extract and count unique brands"""
        brand_counts = Counter()
        
        for product in products:
            brand_counts[product.brand] += 1
        
        # Merge similar brands
        merged_brands = self._merge_similar_brands(dict(brand_counts))
        
        return merged_brands
    
    def _merge_similar_brands(self, brands: Dict[str, int], similarity_threshold: float = 0.8) -> Dict[str, int]:
        """Merge brands with similar names"""
        merged = {}
        processed = set()
        
        for brand1, count1 in brands.items():
            if brand1 in processed:
                continue
                
            merged_count = count1
            merged[brand1] = merged_count
            processed.add(brand1)
            
            # Check for similar brands
            for brand2, count2 in brands.items():
                if brand2 in processed or brand1 == brand2:
                    continue
                
                similarity = SequenceMatcher(None, brand1.lower(), brand2.lower()).ratio()
                if similarity >= similarity_threshold:
                    merged[brand1] += count2
                    processed.add(brand2)
                    self.logger.debug(f"Merged '{brand2}' into '{brand1}' (similarity: {similarity:.2f})")
        
        return merged
    
    def _categorize_products(self, products: List[Product]) -> List[Product]:
        """Categorize products based on name and description"""
        for product in products:
            if product.category == "Uncategorized" or not product.category:
                # Try to infer category from product name and description
                text = f"{product.name} {product.description}".lower()
                
                best_category = "Other"
                best_score = 0
                
                for category, keywords in self.category_patterns.items():
                    score = sum(1 for keyword in keywords if keyword in text)
                    if score > best_score:
                        best_score = score
                        best_category = category
                
                product.category = best_category if best_score > 0 else "Other"
                
                self.logger.debug(f"Categorized '{product.name}' as '{product.category}' (score: {best_score})")
        
        return products
    
    def _build_hierarchical_tree(self, products: List[Product], brands: Dict[str, int]) -> Dict[str, Any]:
        """Build the final hierarchical tree structure"""
        # Group products by brand and category
        brand_structure = defaultdict(lambda: defaultdict(list))
        
        for product in products:
            brand_structure[product.brand][product.category].append(product)
        
        # Build tree structure
        root = TreeNode(
            name="Brand Tree",
            type="root",
            children=[],
            data={
                "total_brands": len(brands),
                "total_products": len(products),
                "creation_timestamp": self._get_timestamp()
            }
        )
        
        # Sort brands by product count (descending)
        sorted_brands = sorted(brands.items(), key=lambda x: x[1], reverse=True)
        
        for brand_name, product_count in sorted_brands:
            brand_products = brand_structure[brand_name]
            
            brand_node = TreeNode(
                name=brand_name,
                type="brand",
                children=[],
                data={
                    "total_products": product_count,
                    "categories": list(brand_products.keys())
                },
                product_count=product_count
            )
            
            # Sort categories by product count
            sorted_categories = sorted(
                brand_products.items(), 
                key=lambda x: len(x[1]), 
                reverse=True
            )
            
            for category_name, category_products in sorted_categories:
                category_node = TreeNode(
                    name=category_name,
                    type="category",
                    children=[],
                    data={
                        "product_count": len(category_products),
                        "avg_price": self._calculate_avg_price(category_products),
                        "price_range": self._calculate_price_range(category_products)
                    },
                    product_count=len(category_products)
                )
                
                # Sort products by name
                sorted_products = sorted(category_products, key=lambda p: p.name)
                
                for product in sorted_products:
                    product_node = TreeNode(
                        name=product.name,
                        type="product",
                        children=[],
                        data={
                            "id": product.id,
                            "price": product.price,
                            "url": product.url,
                            "description": product.description[:200] + "..." if len(product.description) > 200 else product.description,
                            "images": product.images,
                            "confidence": product.confidence
                        },
                        product_count=1
                    )
                    category_node.children.append(product_node)
                
                brand_node.children.append(category_node)
            
            root.children.append(brand_node)
        
        # Convert to dictionary format
        return self._tree_node_to_dict(root)
    
    def _tree_node_to_dict(self, node: TreeNode) -> Dict[str, Any]:
        """Convert TreeNode to dictionary format"""
        return {
            "name": node.name,
            "type": node.type,
            "product_count": node.product_count,
            "data": node.data,
            "children": [self._tree_node_to_dict(child) for child in node.children]
        }
    
    def _calculate_avg_price(self, products: List[Product]) -> Optional[float]:
        """Calculate average price for products"""
        prices = [p.price for p in products if p.price is not None]
        return sum(prices) / len(prices) if prices else None
    
    def _calculate_price_range(self, products: List[Product]) -> Dict[str, Optional[float]]:
        """Calculate price range for products"""
        prices = [p.price for p in products if p.price is not None]
        if prices:
            return {"min": min(prices), "max": max(prices)}
        return {"min": None, "max": None}
    
    def _parse_price(self, price_str: Any) -> Optional[float]:
        """Parse price from various formats"""
        if price_str is None:
            return None
        
        if isinstance(price_str, (int, float)):
            return float(price_str)
        
        if isinstance(price_str, str):
            # Remove currency symbols and extract numbers
            cleaned = re.sub(r'[^\d.,]', '', price_str)
            if cleaned:
                try:
                    # Handle different decimal separators
                    if ',' in cleaned and '.' in cleaned:
                        # Assume format like "1,234.56"
                        cleaned = cleaned.replace(',', '')
                    elif ',' in cleaned:
                        # Could be "1234,56" or "1,234"
                        if len(cleaned.split(',')[-1]) <= 2:
                            cleaned = cleaned.replace(',', '.')
                        else:
                            cleaned = cleaned.replace(',', '')
                    
                    return float(cleaned)
                except ValueError:
                    pass
        
        return None
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Remove extra whitespace and normalize
        cleaned = ' '.join(text.split())
        
        # Remove special characters but keep basic punctuation
        cleaned = re.sub(r'[^\w\s\-.,!?()]', '', cleaned)
        
        return cleaned.strip()
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def export_tree(self, tree: Dict[str, Any], format: str = 'json') -> str:
        """Export tree in various formats"""
        if format.lower() == 'json':
            return json.dumps(tree, indent=2, ensure_ascii=False)
        
        elif format.lower() == 'csv':
            return self._export_to_csv(tree)
        
        elif format.lower() == 'txt':
            return self._export_to_text(tree)
        
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def _export_to_csv(self, tree: Dict[str, Any]) -> str:
        """Export tree to CSV format"""
        lines = ["Brand,Category,Product,Price,URL,Description"]
        
        def traverse_tree(node, brand="", category=""):
            if node['type'] == 'brand':
                brand = node['name']
                for child in node['children']:
                    traverse_tree(child, brand, category)
            
            elif node['type'] == 'category':
                category = node['name']
                for child in node['children']:
                    traverse_tree(child, brand, category)
            
            elif node['type'] == 'product':
                data = node['data']
                price = data.get('price', '')
                url = data.get('url', '')
                description = data.get('description', '').replace('"', '""')
                
                lines.append(f'"{brand}","{category}","{node["name"]}","{price}","{url}","{description}"')
        
        for child in tree['children']:
            traverse_tree(child)
        
        return '\n'.join(lines)
    
    def _export_to_text(self, tree: Dict[str, Any], level: int = 0) -> str:
        """Export tree to text format"""
        lines = []
        indent = "  " * level
        
        if tree['type'] == 'root':
            lines.append(f"{tree['name']}")
            lines.append(f"Total Brands: {tree['data']['total_brands']}")
            lines.append(f"Total Products: {tree['data']['total_products']}")
            lines.append("-" * 50)
        else:
            symbol = "🏷️" if tree['type'] == 'brand' else "📁" if tree['type'] == 'category' else "📦"
            lines.append(f"{indent}{symbol} {tree['name']} ({tree['product_count']} products)")
        
        for child in tree.get('children', []):
            lines.extend(self._export_to_text(child, level + 1).split('\n'))
        
        return '\n'.join(lines)
    
    def get_tree_stats(self, tree: Dict[str, Any]) -> Dict[str, Any]:
        """Get statistics about the tree"""
        stats = {
            'total_brands': 0,
            'total_categories': 0,
            'total_products': 0,
            'brands_with_multiple_categories': 0,
            'categories_per_brand': {},
            'products_per_brand': {},
            'products_per_category': {}
        }
        
        for brand_node in tree.get('children', []):
            if brand_node['type'] == 'brand':
                brand_name = brand_node['name']
                stats['total_brands'] += 1
                stats['products_per_brand'][brand_name] = brand_node['product_count']
                
                categories = brand_node.get('children', [])
                stats['categories_per_brand'][brand_name] = len(categories)
                
                if len(categories) > 1:
                    stats['brands_with_multiple_categories'] += 1
                
                for category_node in categories:
                    if category_node['type'] == 'category':
                        category_name = category_node['name']
                        stats['total_categories'] += 1
                        stats['products_per_category'][f"{brand_name} - {category_name}"] = category_node['product_count']
                        stats['total_products'] += category_node['product_count']
        
        return stats