import json
from typing import List, Dict, Any, Optional
from collections import defaultdict, Counter
import re


class BrandTreeBuilder:
    """Build hierarchical brand tree from products using simple clustering"""
    
    def __init__(self):
        self.stopwords = {
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before',
            'after', 'above', 'below', 'between', 'among', 'a', 'an', 'is', 'are'
        }
    
    def build_tree(self, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Build brand tree from products"""
        print(f"Building brand tree from {len(products)} products")
        
        # Group products by brand
        brand_groups = defaultdict(list)
        for product in products:
            brand = product.get('brand', 'Unknown Brand')
            if not brand:
                brand = 'Unknown Brand'
            brand_groups[brand].append(product)
        
        # Build tree structure
        tree = {
            'name': 'All Brands',
            'type': 'root',
            'children': [],
            'product_count': len(products)
        }
        
        for brand_name, brand_products in brand_groups.items():
            brand_node = self._build_brand_node(brand_name, brand_products)
            tree['children'].append(brand_node)
        
        # Sort brands by product count
        tree['children'].sort(key=lambda x: x['product_count'], reverse=True)
        
        return tree
    
    def _build_brand_node(self, brand_name: str, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Build a brand node with categories"""
        # Categorize products by keywords in titles
        categories = self._categorize_products(products)
        
        brand_node = {
            'name': brand_name,
            'type': 'brand',
            'product_count': len(products),
            'children': [],
            'representative_products': self._get_representative_products(products, 3)
        }
        
        for category_name, category_products in categories.items():
            category_node = {
                'name': category_name,
                'type': 'category',
                'product_count': len(category_products),
                'products': [self._product_summary(p) for p in category_products[:10]],  # Limit products shown
                'representative_products': self._get_representative_products(category_products, 2)
            }
            brand_node['children'].append(category_node)
        
        # Sort categories by product count
        brand_node['children'].sort(key=lambda x: x['product_count'], reverse=True)
        
        return brand_node
    
    def _categorize_products(self, products: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Simple categorization based on keywords in product titles"""
        categories = defaultdict(list)
        
        # Define category keywords
        category_keywords = {
            'Shoes': ['shoe', 'sneaker', 'boot', 'sandal', 'heel', 'loafer', 'trainer'],
            'Clothing': ['shirt', 'pants', 'dress', 'jacket', 'sweater', 'hoodie', 'jeans', 'top'],
            'Accessories': ['bag', 'watch', 'jewelry', 'belt', 'hat', 'scarf', 'sunglasses'],
            'Electronics': ['phone', 'laptop', 'tablet', 'headphone', 'speaker', 'camera', 'tv'],
            'Home': ['furniture', 'decor', 'kitchen', 'bedding', 'lighting', 'storage'],
            'Beauty': ['makeup', 'skincare', 'perfume', 'cosmetic', 'beauty', 'care'],
            'Sports': ['fitness', 'exercise', 'workout', 'sport', 'athletic', 'gym'],
        }
        
        for product in products:
            title = product.get('title', '').lower()
            description = product.get('description', '').lower()
            text = f"{title} {description}"
            
            categorized = False
            for category, keywords in category_keywords.items():
                if any(keyword in text for keyword in keywords):
                    categories[category].append(product)
                    categorized = True
                    break
            
            if not categorized:
                categories['Other'].append(product)
        
        return dict(categories)
    
    def _get_representative_products(self, products: List[Dict[str, Any]], count: int) -> List[Dict[str, Any]]:
        """Get representative products (with images preferred)"""
        # Prefer products with images and complete data
        scored_products = []
        
        for product in products:
            score = 0
            if product.get('images'):
                score += 2
            if product.get('price'):
                score += 1
            if product.get('description'):
                score += 1
            if product.get('sku'):
                score += 1
            
            scored_products.append((score, product))
        
        # Sort by score and take top products
        scored_products.sort(key=lambda x: x[0], reverse=True)
        return [self._product_summary(p[1]) for p in scored_products[:count]]
    
    def _product_summary(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """Create a summary of product for tree display"""
        return {
            'id': product.get('id'),
            'title': product.get('title'),
            'price': product.get('price'),
            'url': product.get('url'),
            'image': product.get('images', [{}])[0].get('url') if product.get('images') else None,
            'brand': product.get('brand')
        }
    
    def export_tree(self, tree: Dict[str, Any], format: str = 'json') -> str:
        """Export tree in various formats"""
        if format == 'json':
            return json.dumps(tree, indent=2, ensure_ascii=False)
        elif format == 'csv':
            return self._tree_to_csv(tree)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _tree_to_csv(self, tree: Dict[str, Any]) -> str:
        """Convert tree to CSV format"""
        lines = ['Brand,Category,Product Count,Sample Products']
        
        for brand in tree.get('children', []):
            brand_name = brand['name']
            
            if brand.get('children'):
                for category in brand['children']:
                    category_name = category['name']
                    product_count = category['product_count']
                    sample_products = '; '.join([
                        p['title'] for p in category.get('representative_products', [])[:3]
                    ])
                    lines.append(f'"{brand_name}","{category_name}",{product_count},"{sample_products}"')
            else:
                product_count = brand['product_count']
                sample_products = '; '.join([
                    p['title'] for p in brand.get('representative_products', [])[:3]
                ])
                lines.append(f'"{brand_name}","All",{product_count},"{sample_products}"')
        
        return '\n'.join(lines)