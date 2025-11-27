#!/usr/bin/env python3
"""
Biore Brand Tree Generator
Complete hierarchical brand structure based on MyKaoShop.com analysis
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
import json
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np
from datetime import datetime

@dataclass
class ProductNode:
    """Individual product in the brand tree"""
    name: str
    price: str
    url: str = ""
    description: str = ""
    product_type: str = ""
    target_audience: str = ""
    key_ingredients: List[str] = field(default_factory=list)
    benefits: List[str] = field(default_factory=list)
    size_variants: List[str] = field(default_factory=list)

@dataclass
class CategoryNode:
    """Category node in the brand tree"""
    name: str
    level: int
    parent: Optional[str] = None
    children: List[str] = field(default_factory=list)
    products: List[ProductNode] = field(default_factory=list)
    description: str = ""
    target_market: str = ""
    key_benefits: List[str] = field(default_factory=list)
    price_range: str = ""
    category_type: str = ""

class BioreBrandTree:
    """Complete Biore brand tree structure"""
    
    def __init__(self):
        self.tree: Dict[str, CategoryNode] = {}
        self.products: List[ProductNode] = []
        self._build_complete_tree()
    
    def _build_complete_tree(self):
        """Build the complete Biore brand tree structure"""
        
        # Level 0: Parent Company
        self._add_root_level()
        
        # Level 1: Brand Level  
        self._add_brand_level()
        
        # Level 2: Main Categories
        self._add_main_categories()
        
        # Level 3: Sub-categories
        self._add_subcategories()
        
        # Level 4: Product Lines
        self._add_product_lines()
        
        # Level 5: Individual Products
        self._add_individual_products()
    
    def _add_root_level(self):
        """Level 0: Kao Corporation"""
        kao_corp = CategoryNode(
            name="Kao Corporation",
            level=0,
            description="Japanese multinational consumer goods company founded in 1887",
            target_market="Global beauty and personal care",
            key_benefits=["Japanese innovation", "Quality assurance", "Research & development"],
            category_type="parent_company"
        )
        self.tree["Kao Corporation"] = kao_corp
    
    def _add_brand_level(self):
        """Level 1: Biore Brand"""
        biore_brand = CategoryNode(
            name="Bioré",
            level=1,
            parent="Kao Corporation",
            description="Japanese skincare brand specializing in pore care and deep cleansing",
            target_market="Global consumers aged 13-45 with pore concerns",
            key_benefits=["Pore expertise", "Japanese technology", "Dermatologist tested"],
            category_type="brand"
        )
        
        self.tree["Bioré"] = biore_brand
        self.tree["Kao Corporation"].children.append("Bioré")
    
    def _add_main_categories(self):
        """Level 2: Main product categories"""
        
        main_categories = [
            {
                "name": "Pore Care Solutions",
                "description": "Complete pore care system for blackhead removal and pore refinement",
                "target_market": "All skin types with visible pores and blackheads",
                "key_benefits": ["Instant blackhead removal", "Pore refinement", "Deep cleansing"],
                "price_range": "$7.99 - $17.99"
            },
            {
                "name": "Daily Cleansing",
                "description": "Everyday cleansing products for maintaining clear, healthy skin",
                "target_market": "Daily skincare routine users",
                "key_benefits": ["Daily maintenance", "Oil control", "Deep pore cleansing"],
                "price_range": "$7.99 - $12.99"
            },
            {
                "name": "Sun Protection",
                "description": "UV protection with skincare benefits for daily use",
                "target_market": "Health-conscious consumers seeking dual benefits",
                "key_benefits": ["SPF 50 protection", "Hydration", "Anti-aging"],
                "price_range": "$12.99 - $18.99"
            },
            {
                "name": "Value Collections",
                "description": "Curated bundles and best-selling combinations",
                "target_market": "Value-conscious shoppers and first-time users",
                "key_benefits": ["Cost savings", "Product discovery", "Complete routines"],
                "price_range": "$17.08 - $26.98"
            },
            {
                "name": "Men's Grooming",
                "description": "Specialized formulations for male skin concerns",
                "target_market": "Men aged 18-45 with oily skin and large pores",
                "key_benefits": ["Oil control", "Stronger formulations", "Quick results"],
                "price_range": "$7.99 - $15.99"
            }
        ]
        
        for category in main_categories:
            cat_node = CategoryNode(
                name=category["name"],
                level=2,
                parent="Bioré",
                description=category["description"],
                target_market=category["target_market"],
                key_benefits=category["key_benefits"],
                price_range=category["price_range"],
                category_type="main_category"
            )
            
            self.tree[category["name"]] = cat_node
            self.tree["Bioré"].children.append(category["name"])
    
    def _add_subcategories(self):
        """Level 3: Subcategories"""
        
        subcategories = {
            "Pore Care Solutions": [
                {
                    "name": "Pore Strips",
                    "description": "Instant blackhead and whitehead removal strips",
                    "benefits": ["10-minute results", "Visible proof", "Multiple variants"]
                },
                {
                    "name": "Pore Masks",
                    "description": "Weekly treatment masks for pore refinement",
                    "benefits": ["Deep treatment", "Bubbling action", "Pore tightening"]
                },
                {
                    "name": "Specialized Treatments",
                    "description": "Targeted solutions for specific pore concerns",
                    "benefits": ["Problem-specific", "Advanced formulas", "Professional results"]
                }
            ],
            "Daily Cleansing": [
                {
                    "name": "Charcoal Cleansers",
                    "description": "Daily cleansers with activated charcoal",
                    "benefits": ["Oil absorption", "Deep cleaning", "Pore purification"]
                },
                {
                    "name": "Foam Cleansers",
                    "description": "Gentle foaming cleansers for daily use",
                    "benefits": ["Gentle formula", "Daily use", "pH balanced"]
                }
            ],
            "Value Collections": [
                {
                    "name": "Best Sellers",
                    "description": "Top-performing Biore products",
                    "benefits": ["Proven popularity", "Entry-level", "Customer favorites"]
                },
                {
                    "name": "Bundle Deals",
                    "description": "Cost-effective product combinations",
                    "benefits": ["Value pricing", "Complete routines", "Trial opportunities"]
                },
                {
                    "name": "Trial Sizes",
                    "description": "Smaller sizes for product testing",
                    "benefits": ["Low commitment", "Travel-friendly", "Product discovery"]
                }
            ]
        }
        
        for parent_name, subcats in subcategories.items():
            for subcat in subcats:
                subcat_node = CategoryNode(
                    name=subcat["name"],
                    level=3,
                    parent=parent_name,
                    description=subcat["description"],
                    key_benefits=subcat["benefits"],
                    category_type="subcategory"
                )
                
                self.tree[subcat["name"]] = subcat_node
                if parent_name in self.tree:
                    self.tree[parent_name].children.append(subcat["name"])
    
    def _add_product_lines(self):
        """Level 4: Product lines/series"""
        
        product_lines = {
            "Pore Strips": [
                {
                    "name": "Original Series",
                    "description": "Classic deep cleansing pore strips",
                    "benefits": ["Proven formula", "Reliable results", "Universal appeal"]
                },
                {
                    "name": "Charcoal Series", 
                    "description": "Oil control with activated charcoal",
                    "benefits": ["Oil absorption", "Enhanced cleansing", "Oily skin focus"]
                },
                {
                    "name": "Combo Series",
                    "description": "Nose and face combination strips",
                    "benefits": ["Complete coverage", "Multi-area treatment", "Convenience"]
                }
            ],
            "Charcoal Cleansers": [
                {
                    "name": "Deep Pore Series",
                    "description": "Maximum strength charcoal cleansers",
                    "benefits": ["Deep cleaning", "Oil control", "Pore refinement"]
                }
            ],
            "Best Sellers": [
                {
                    "name": "Core Collection",
                    "description": "Essential Biore products for beginners",
                    "benefits": ["Customer proven", "Essential items", "Value pricing"]
                }
            ]
        }
        
        for parent_name, lines in product_lines.items():
            for line in lines:
                line_node = CategoryNode(
                    name=line["name"],
                    level=4,
                    parent=parent_name,
                    description=line["description"],
                    key_benefits=line["benefits"],
                    category_type="product_line"
                )
                
                self.tree[line["name"]] = line_node
                if parent_name in self.tree:
                    self.tree[parent_name].children.append(line["name"])
    
    def _add_individual_products(self):
        """Level 5: Individual products"""
        
        products_data = [
            # Original Pore Strips
            {
                "name": "The Original Deep Cleansing Pore Strips",
                "parent": "Original Series",
                "price": "From $7.99",
                "description": "The classic pore strip that started it all",
                "product_type": "Pore Strip",
                "target_audience": "All skin types",
                "key_ingredients": ["Witch Hazel", "Menthol"],
                "benefits": ["Instant blackhead removal", "10-minute treatment", "Visible results"],
                "size_variants": ["6 strips", "14 strips"]
            },
            {
                "name": "Nose+Face Deep Cleansing Pore Strips",
                "parent": "Combo Series", 
                "price": "From $10.99",
                "description": "Complete pore strip system for nose and face",
                "product_type": "Pore Strip Combo",
                "target_audience": "Full-face pore concerns",
                "key_ingredients": ["Tea Tree Oil", "Witch Hazel"],
                "benefits": ["Multi-area treatment", "Complete coverage", "Convenience"],
                "size_variants": ["6 nose + 6 face strips"]
            },
            {
                "name": "Oil Control Charcoal Deep Cleansing Pore Strips",
                "parent": "Charcoal Series",
                "price": "From $7.99", 
                "description": "Charcoal-infused strips for oily skin",
                "product_type": "Charcoal Pore Strip",
                "target_audience": "Oily skin types",
                "key_ingredients": ["Activated Charcoal", "Natural Extracts"],
                "benefits": ["Oil absorption", "Deep cleansing", "Blackhead removal"],
                "size_variants": ["6 strips", "14 strips"]
            },
            {
                "name": "Men's Oil Control Charcoal Deep Cleansing Pore Strips",
                "parent": "Charcoal Series",
                "price": "$7.99",
                "description": "Stronger formula designed for men's skin",
                "product_type": "Men's Pore Strip",
                "target_audience": "Men with oily skin",
                "key_ingredients": ["Activated Charcoal", "Menthol"],
                "benefits": ["Extra strength", "Oil control", "Quick results"],
                "size_variants": ["8 strips"]
            },
            # Cleansers
            {
                "name": "Oil Control Deep Pore Charcoal Cleanser",
                "parent": "Deep Pore Series",
                "price": "From $7.99",
                "description": "Daily cleanser with activated charcoal",
                "product_type": "Daily Cleanser",
                "target_audience": "Oily and combination skin",
                "key_ingredients": ["Activated Charcoal", "Salicylic Acid"],
                "benefits": ["Daily oil control", "Deep pore cleansing", "Prevents blackheads"],
                "size_variants": ["4 oz", "6.77 oz"]
            },
            # Masks
            {
                "name": "Pore Refining Bubbling Nose Mask",
                "parent": "Pore Masks",
                "price": "$17.99",
                "description": "Self-heating bubbling mask for pore refinement",
                "product_type": "Treatment Mask",
                "target_audience": "Visible pore concerns",
                "key_ingredients": ["Clay", "Heating agents"],
                "benefits": ["Self-heating action", "Pore tightening", "Weekly treatment"],
                "size_variants": ["Single use"]
            },
            # Sun Protection
            {
                "name": "UV Aqua Rich Hydrating Facial Moisturizer SPF 50",
                "parent": "Sun Protection",
                "price": "$12.99",
                "description": "Lightweight moisturizer with high SPF protection",
                "product_type": "Daily Moisturizer",
                "target_audience": "Daily sun protection seekers",
                "key_ingredients": ["Hyaluronic Acid", "UV filters"],
                "benefits": ["SPF 50 protection", "Hydration", "Lightweight feel"],
                "size_variants": ["1.7 oz"]
            },
            # Bundles
            {
                "name": "Value Size Best Sellers Bundle",
                "parent": "Core Collection",
                "price": "$24.28 (was $26.98)",
                "description": "Collection of top Biore products in value sizes",
                "product_type": "Product Bundle",
                "target_audience": "Value shoppers",
                "benefits": ["10% savings", "Popular products", "Complete routine"],
                "size_variants": ["Bundle pack"]
            },
            {
                "name": "Blackheads and Whiteheads Bundle", 
                "parent": "Bundle Deals",
                "price": "$17.08 (was $18.98)",
                "description": "Targeted bundle for blackhead and whitehead removal",
                "product_type": "Treatment Bundle",
                "target_audience": "Specific skin concerns",
                "benefits": ["Problem-focused", "Cost savings", "Complete solution"],
                "size_variants": ["Bundle pack"]
            },
            {
                "name": "Pore Strip Best Sellers Trial Bundle",
                "parent": "Trial Sizes",
                "price": "$19.99 (was $23.97)",
                "description": "Trial sizes of best-selling pore strips",
                "product_type": "Trial Bundle",
                "target_audience": "First-time users",
                "benefits": ["Product discovery", "Lower commitment", "Variety"],
                "size_variants": ["Trial sizes"]
            }
        ]
        
        for product_data in products_data:
            product = ProductNode(
                name=product_data["name"],
                price=product_data["price"],
                description=product_data["description"],
                product_type=product_data["product_type"],
                target_audience=product_data["target_audience"],
                key_ingredients=product_data["key_ingredients"],
                benefits=product_data["benefits"],
                size_variants=product_data["size_variants"]
            )
            
            parent_name = product_data["parent"]
            if parent_name in self.tree:
                self.tree[parent_name].products.append(product)
            
            self.products.append(product)
    
    def print_tree(self, node_name: str = "Kao Corporation", level: int = 0):
        """Print the brand tree structure"""
        if node_name not in self.tree:
            return
        
        node = self.tree[node_name]
        indent = "  " * level
        
        # Tree connectors
        if level == 0:
            connector = "🏢 "
        elif level == 1:
            connector = "├─ 🌟 "
        elif level == 2:
            connector = "├─ 📦 "
        elif level == 3:
            connector = "├─ 📂 "
        elif level == 4:
            connector = "├─ 📋 "
        else:
            connector = "├─ "
        
        # Print node
        print(f"{indent}{connector}{node.name}")
        if hasattr(node, 'price_range') and node.price_range:
            print(f"{indent}    💰 {node.price_range}")
        if node.products:
            print(f"{indent}    🛍️  {len(node.products)} products")
        
        # Print products for leaf nodes
        if node.products and level >= 4:
            for product in node.products:
                print(f"{indent}      • {product.name} ({product.price})")
        
        # Print children
        for child in node.children:
            self.print_tree(child, level + 1)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get brand tree statistics"""
        stats = {
            "total_categories": len(self.tree),
            "total_products": len(self.products),
            "categories_by_level": {},
            "products_by_category": {},
            "price_analysis": {}
        }
        
        # Categories by level
        for node in self.tree.values():
            level = f"Level {node.level}"
            if level not in stats["categories_by_level"]:
                stats["categories_by_level"][level] = 0
            stats["categories_by_level"][level] += 1
        
        # Products by category
        for node in self.tree.values():
            if node.products:
                stats["products_by_category"][node.name] = len(node.products)
        
        # Price analysis
        prices = []
        for product in self.products:
            price_text = product.price.replace("From ", "").replace("$", "").replace(" (was", "").split()[0]
            try:
                price = float(price_text)
                prices.append(price)
            except:
                continue
        
        if prices:
            stats["price_analysis"] = {
                "min_price": min(prices),
                "max_price": max(prices),
                "avg_price": sum(prices) / len(prices),
                "total_products_with_price": len(prices)
            }
        
        return stats
    
    def export_to_json(self, filename: str = "biore_brand_tree.json"):
        """Export brand tree to JSON"""
        export_data = {
            "brand_tree": {},
            "products": [],
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_categories": len(self.tree),
                "total_products": len(self.products)
            }
        }
        
        # Convert tree to JSON-serializable format
        for name, node in self.tree.items():
            export_data["brand_tree"][name] = {
                "name": node.name,
                "level": node.level,
                "parent": node.parent,
                "children": node.children,
                "description": node.description,
                "target_market": node.target_market,
                "key_benefits": node.key_benefits,
                "price_range": node.price_range,
                "category_type": node.category_type,
                "product_count": len(node.products)
            }
        
        # Convert products to JSON-serializable format
        for product in self.products:
            export_data["products"].append({
                "name": product.name,
                "price": product.price,
                "description": product.description,
                "product_type": product.product_type,
                "target_audience": product.target_audience,
                "key_ingredients": product.key_ingredients,
                "benefits": product.benefits,
                "size_variants": product.size_variants
            })
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Brand tree exported to {filename}")
    
    def visualize_tree(self, save_path: str = "biore_brand_tree.png"):
        """Create a visual representation of the brand tree"""
        fig, ax = plt.subplots(1, 1, figsize=(16, 12))
        
        # Define colors for each level
        colors = {
            0: '#FF6B6B',  # Red for corporation
            1: '#4ECDC4',  # Teal for brand
            2: '#45B7D1',  # Blue for main categories  
            3: '#96CEB4',  # Green for subcategories
            4: '#FFEAA7',  # Yellow for product lines
            5: '#DDA0DD'   # Purple for products
        }
        
        # Calculate positions
        y_positions = {}
        current_y = 0
        
        def calculate_positions(node_name, level=0, parent_x=0):
            nonlocal current_y
            
            if node_name not in self.tree:
                return
                
            node = self.tree[node_name]
            
            # Calculate x position based on level
            x = level * 3
            
            # Calculate y position
            y = current_y
            current_y += 2
            
            y_positions[node_name] = (x, y)
            
            # Draw node
            rect = FancyBboxPatch(
                (x-0.8, y-0.3), 1.6, 0.6,
                boxstyle="round,pad=0.1",
                facecolor=colors.get(level, '#CCCCCC'),
                edgecolor='white',
                linewidth=2,
                alpha=0.8
            )
            ax.add_patch(rect)
            
            # Add text
            ax.text(x, y, node.name, ha='center', va='center',
                   fontsize=max(6, 10-level), fontweight='bold',
                   color='white' if level < 3 else 'black')
            
            # Draw connection to parent
            if node.parent and node.parent in y_positions:
                parent_x, parent_y = y_positions[node.parent]
                ax.plot([parent_x+0.8, x-0.8], [parent_y, y], 
                       'k-', alpha=0.6, linewidth=2)
            
            # Process children
            for child in node.children:
                calculate_positions(child, level+1, x)
        
        # Start visualization
        calculate_positions("Kao Corporation")
        
        ax.set_xlim(-2, 18)
        ax.set_ylim(-2, current_y+2)
        ax.set_aspect('equal')
        ax.axis('off')
        
        plt.title('Bioré Brand Tree Structure', fontsize=20, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"✅ Brand tree visualization saved to {save_path}")

def main():
    """Main execution function"""
    print("🌳 Bioré Brand Tree Generator")
    print("=" * 50)
    
    # Create brand tree
    brand_tree = BioreBrandTree()
    
    # Print tree structure
    print("\n📊 COMPLETE BRAND TREE STRUCTURE:")
    print("-" * 50)
    brand_tree.print_tree()
    
    # Display statistics
    print(f"\n📈 BRAND TREE STATISTICS:")
    print("-" * 30)
    stats = brand_tree.get_statistics()
    
    print(f"Total Categories: {stats['total_categories']}")
    print(f"Total Products: {stats['total_products']}")
    
    print("\nCategories by Level:")
    for level, count in stats["categories_by_level"].items():
        print(f"  {level}: {count} categories")
    
    print("\nProducts by Category:")
    for category, count in stats["products_by_category"].items():
        print(f"  {category}: {count} products")
    
    if "price_analysis" in stats:
        price_stats = stats["price_analysis"]
        print(f"\nPrice Analysis:")
        print(f"  Price Range: ${price_stats['min_price']:.2f} - ${price_stats['max_price']:.2f}")
        print(f"  Average Price: ${price_stats['avg_price']:.2f}")
    
    # Export data
    print(f"\n💾 EXPORTING DATA...")
    brand_tree.export_to_json()
    brand_tree.visualize_tree()
    
    print(f"\n✅ Brand tree analysis complete!")
    print(f"📁 Files generated:")
    print(f"   • biore_brand_tree.json (structured data)")
    print(f"   • biore_brand_tree.png (visual diagram)")

if __name__ == "__main__":
    main()