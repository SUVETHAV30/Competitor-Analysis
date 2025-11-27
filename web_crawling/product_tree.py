import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import math
import pandas as pd
from collections import defaultdict
import json
from datetime import datetime

# Optional imports with fallbacks
try:
    import requests
    from bs4 import BeautifulSoup
    WEB_SCRAPING_AVAILABLE = True
except ImportError:
    WEB_SCRAPING_AVAILABLE = False
    print("⚠️  Web scraping libraries not available. Using sample data only.")

class BioreInteractiveBrandTree:
    """
    Creates an interactive hierarchical brand tree visualization for Bioré
    Similar to the network diagram you showed, with brand -> categories -> products
    """
    
    def __init__(self):
        self.brand_data = self._initialize_biore_data()
        self.fig = None
        
    def _initialize_biore_data(self):
        """Initialize comprehensive Bioré product data"""
        return {
            'brand': 'Bioré',
            'categories': {
                'Cleansers': {
                    'color': '#FF6B6B',
                    'products': [
                        'Deep Cleansing Pore Strips',
                        'Charcoal Daily Facial Cleanser',
                        'Baking Soda Pore Cleanser',
                        'Salicylic Acid Pore Cleanser',
                        'Oil Control Foaming Cleanser',
                        'Gentle Daily Cleanser',
                        'Deep Clean Gel Cleanser',
                        'Micellar Cleansing Water'
                    ]
                },
                'Masks & Treatments': {
                    'color': '#4ECDC4',
                    'products': [
                        'Charcoal Self-Heating One Minute Mask',
                        'Clay Mask with Charcoal',
                        'Pore Minimizing Treatment',
                        'Intensive Hydrating Mask',
                        'Anti-Blackhead Treatment',
                        'Overnight Renewal Mask',
                        'Vitamin C Brightening Mask'
                    ]
                },
                'Pore Strips': {
                    'color': '#45B7D1',
                    'products': [
                        'Original Pore Strips',
                        'Charcoal Pore Strips',
                        'Ultra Pore Strips',
                        'Deep Cleansing Pore Strips (Nose)',
                        'Pore Strips for Chin & Forehead',
                        'Instant Clean Pore Strips',
                        'Extra Strong Pore Strips'
                    ]
                },
                'Exfoliators': {
                    'color': '#96CEB4',
                    'products': [
                        'Daily Scrub with Charcoal',
                        'Gentle Exfoliating Scrub',
                        'Pore Refining Scrub',
                        'Brightening Daily Scrub',
                        'Deep Clean Exfoliating Cleanser',
                        'Micro-Bead Face Scrub'
                    ]
                },
                'Moisturizers': {
                    'color': '#FFEAA7',
                    'products': [
                        'Oil-Free Daily Moisturizer',
                        'Hydrating Gel Moisturizer',
                        'Anti-Aging Daily Cream',
                        'Sensitive Skin Moisturizer',
                        'Night Repair Moisturizer',
                        'SPF Daily Moisturizer'
                    ]
                },
                'Specialty Care': {
                    'color': '#DDA0DD',
                    'products': [
                        'Acne Fighting Face Wash',
                        'Dark Spot Corrector',
                        'Pore Tightening Serum',
                        'Oil Absorbing Sheets',
                        'Blackhead Remover Tool',
                        'Sensitive Eye Makeup Remover'
                    ]
                }
            }
        }
    
    def create_hierarchical_tree(self, layout_type='circular'):
        """
        Create the hierarchical brand tree visualization
        layout_type: 'circular', 'pyramid', or 'network'
        """
        
        # Prepare data for visualization
        nodes = []
        edges = []
        node_colors = []
        node_sizes = []
        node_texts = []
        positions = {}
        
        # Brand node (root)
        nodes.append(self.brand_data['brand'])
        node_colors.append('#2C3E50')  # Dark blue for brand
        node_sizes.append(60)
        node_texts.append(f"<b>{self.brand_data['brand']}</b><br>Skincare Brand")
        
        if layout_type == 'circular':
            positions[0] = (0, 0)  # Brand at center
        elif layout_type == 'pyramid':
            positions[0] = (0, 2)  # Brand at top
        
        # Category nodes
        category_names = list(self.brand_data['categories'].keys())
        num_categories = len(category_names)
        
        for i, (cat_name, cat_data) in enumerate(self.brand_data['categories'].items()):
            cat_index = len(nodes)
            nodes.append(cat_name)
            node_colors.append(cat_data['color'])
            node_sizes.append(40)
            node_texts.append(f"<b>{cat_name}</b><br>{len(cat_data['products'])} Products")
            
            # Connect to brand
            edges.append((0, cat_index))
            
            # Position categories
            if layout_type == 'circular':
                angle = 2 * math.pi * i / num_categories
                radius = 3
                x = radius * math.cos(angle)
                y = radius * math.sin(angle)
                positions[cat_index] = (x, y)
            elif layout_type == 'pyramid':
                # Arrange categories in a line below brand
                x = (i - (num_categories-1)/2) * 2
                positions[cat_index] = (x, 1)
            
            # Product nodes for this category
            products = cat_data['products']
            num_products = len(products)
            
            for j, product in enumerate(products):
                prod_index = len(nodes)
                nodes.append(product)
                node_colors.append('#ECF0F1')  # Light gray for products
                node_sizes.append(25)
                node_texts.append(f"<b>{product}</b><br>Category: {cat_name}")
                
                # Connect to category
                edges.append((cat_index, prod_index))
                
                # Position products
                if layout_type == 'circular':
                    # Arrange products around their category
                    if num_products > 1:
                        prod_angle = angle + (j - (num_products-1)/2) * (math.pi/6) / num_products
                    else:
                        prod_angle = angle
                    prod_radius = radius + 2
                    prod_x = prod_radius * math.cos(prod_angle)
                    prod_y = prod_radius * math.sin(prod_angle)
                    positions[prod_index] = (prod_x, prod_y)
                elif layout_type == 'pyramid':
                    # Arrange products below their category
                    base_x = (i - (num_categories-1)/2) * 2
                    prod_x = base_x + (j - (num_products-1)/2) * 0.5
                    positions[prod_index] = (prod_x, 0)
        
        return self._create_plotly_tree(nodes, edges, node_colors, node_sizes, node_texts, positions, layout_type)
    
    def _create_plotly_tree(self, nodes, edges, node_colors, node_sizes, node_texts, positions, layout_type):
        """Create the Plotly visualization"""
        
        # Create edge traces
        edge_x = []
        edge_y = []
        
        for edge in edges:
            x0, y0 = positions[edge[0]]
            x1, y1 = positions[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        # Edge trace
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=2, color='#888'),
            hoverinfo='none',
            mode='lines'
        )
        
        # Node trace
        node_x = [positions[i][0] for i in range(len(nodes))]
        node_y = [positions[i][1] for i in range(len(nodes))]
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=[node[:20] + '...' if len(node) > 20 else node for node in nodes],
            textposition="middle center",
            textfont=dict(
                size=[12 if i == 0 else 10 if i < 7 else 8 for i in range(len(nodes))],
                color='white'
            ),
            hovertext=node_texts,
            marker=dict(
                size=node_sizes,
                color=node_colors,
                line=dict(width=2, color='white'),
                sizemode='diameter'
            )
        )
        
        # Create figure
        fig = go.Figure(data=[edge_trace, node_trace])
        
        fig.update_layout(
            title=dict(
                text=f'<b>Bioré Brand Tree - {layout_type.title()} Layout</b>',
                x=0.5,
                font=dict(size=20)
            ),
            showlegend=False,
            hovermode='closest',
            margin=dict(b=20,l=5,r=5,t=40),
            annotations=[dict(
                text="Hover over nodes for details. Click and drag to explore.",
                showarrow=False,
                xref="paper", yref="paper",
                x=0.005, y=-0.002,
                xanchor="left", yanchor="bottom",
                font=dict(color="#888", size=12)
            )],
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor='white',
            width=1200,
            height=800
        )
        
        self.fig = fig
        return fig
    
    def create_sunburst_chart(self):
        """Create an alternative sunburst visualization"""
        
        # Prepare data for sunburst
        labels = [self.brand_data['brand']]
        parents = ['']
        values = [1]
        colors = ['#2C3E50']
        
        # Add categories
        for cat_name, cat_data in self.brand_data['categories'].items():
            labels.append(cat_name)
            parents.append(self.brand_data['brand'])
            values.append(len(cat_data['products']))
            colors.append(cat_data['color'])
            
            # Add products
            for product in cat_data['products']:
                labels.append(product)
                parents.append(cat_name)
                values.append(1)
                colors.append('#ECF0F1')
        
        fig = go.Figure(go.Sunburst(
            labels=labels,
            parents=parents,
            values=values,
            branchvalues="total",
            marker=dict(colors=colors),
            hovertemplate='<b>%{label}</b><br>Products: %{value}<extra></extra>',
            maxdepth=3,
        ))
        
        fig.update_layout(
            title="<b>Bioré Brand Portfolio - Sunburst View</b>",
            title_x=0.5,
            font_size=12,
            width=800,
            height=800
        )
        
        return fig
    
    def create_treemap_chart(self):
        """Create a treemap visualization"""
        
        # Prepare data
        categories = []
        products = []
        values = []
        colors = []
        parents = []
        
        # Add brand root
        categories.append(self.brand_data['brand'])
        parents.append('')
        values.append(sum(len(cat['products']) for cat in self.brand_data['categories'].values()))
        colors.append('#2C3E50')
        
        for cat_name, cat_data in self.brand_data['categories'].items():
            # Add category
            categories.append(cat_name)
            parents.append(self.brand_data['brand'])
            values.append(len(cat_data['products']))
            colors.append(cat_data['color'])
            
            # Add products
            for product in cat_data['products']:
                categories.append(product)
                parents.append(cat_name)
                values.append(1)
                colors.append('#ECF0F1')
        
        fig = go.Figure(go.Treemap(
            labels=categories,
            parents=parents,
            values=values,
            textinfo="label+value",
            hovertemplate='<b>%{label}</b><br>Value: %{value}<extra></extra>',
            marker_colors=colors,
            pathbar_textfont_size=15,
            root_color="lightgrey"
        ))
        
        fig.update_layout(
            title="<b>Bioré Brand Portfolio - Treemap View</b>",
            title_x=0.5,
            font_size=12,
            width=1000,
            height=700
        )
        
        return fig
    
    def create_dashboard(self):
        """Create a comprehensive dashboard with multiple views"""
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Brand Tree Network', 'Category Distribution', 
                          'Product Count by Category', 'Brand Portfolio Stats'),
            specs=[[{"type": "scatter"}, {"type": "pie"}],
                   [{"type": "bar"}, {"type": "table"}]]
        )
        
        # 1. Network view (simplified for subplot)
        tree_fig = self.create_hierarchical_tree('pyramid')
        for trace in tree_fig.data:
            fig.add_trace(trace, row=1, col=1)
        
        # 2. Pie chart
        categories = list(self.brand_data['categories'].keys())
        product_counts = [len(self.brand_data['categories'][cat]['products']) 
                         for cat in categories]
        colors = [self.brand_data['categories'][cat]['color'] for cat in categories]
        
        fig.add_trace(go.Pie(
            labels=categories,
            values=product_counts,
            marker_colors=colors,
            textinfo='label+percent',
            hovertemplate='<b>%{label}</b><br>Products: %{value}<extra></extra>'
        ), row=1, col=2)
        
        # 3. Bar chart
        fig.add_trace(go.Bar(
            x=categories,
            y=product_counts,
            marker_color=colors,
            name="Products per Category",
            hovertemplate='<b>%{x}</b><br>Products: %{y}<extra></extra>'
        ), row=2, col=1)
        
        # 4. Stats table
        total_products = sum(product_counts)
        avg_products = total_products / len(categories)
        
        fig.add_trace(go.Table(
            header=dict(values=['Metric', 'Value'],
                       fill_color='paleturquoise',
                       align='left'),
            cells=dict(values=[
                ['Total Categories', 'Total Products', 'Avg Products/Category', 
                 'Largest Category', 'Smallest Category'],
                [len(categories), total_products, f"{avg_products:.1f}",
                 f"{categories[product_counts.index(max(product_counts))]} ({max(product_counts)})",
                 f"{categories[product_counts.index(min(product_counts))]} ({min(product_counts)})"]
            ],
            fill_color='lavender',
            align='left')
        ), row=2, col=2)
        
        fig.update_layout(
            height=1000,
            showlegend=False,
            title_text="<b>Bioré Brand Portfolio Dashboard</b>",
            title_x=0.5
        )
        
        # Update subplot axes
        fig.update_xaxes(showgrid=False, zeroline=False, showticklabels=False, row=1, col=1)
        fig.update_yaxes(showgrid=False, zeroline=False, showticklabels=False, row=1, col=1)
        
        return fig
    
    def export_brand_tree_data(self):
        """Export the brand tree structure as JSON"""
        
        # Create hierarchical structure for export
        export_data = {
            'brand': self.brand_data['brand'],
            'analysis_date': datetime.now().isoformat(),
            'total_categories': len(self.brand_data['categories']),
            'total_products': sum(len(cat['products']) for cat in self.brand_data['categories'].values()),
            'hierarchy': {
                'level_1': self.brand_data['brand'],
                'level_2': {
                    cat_name: {
                        'product_count': len(cat_data['products']),
                        'color': cat_data['color'],
                        'level_3': cat_data['products']
                    }
                    for cat_name, cat_data in self.brand_data['categories'].items()
                }
            }
        }
        
        # Save to file
        filename = f"biore_brand_tree_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"✅ Brand tree data exported to: {filename}")
        return export_data, filename

# Usage examples and demonstration
# Usage examples and demonstration
def test_simple_tree():
    """Simple test function to debug issues"""
    print("🧪 Running simple test...")
    
    try:
        # Initialize the brand tree
        tree = BioreInteractiveBrandTree()
        print("✅ Brand tree initialized")
        
        # Test data structure
        print(f"📊 Categories: {len(tree.brand_data['categories'])}")
        total_products = sum(len(cat['products']) for cat in tree.brand_data['categories'].values())
        print(f"🛍️  Total products: {total_products}")
        
        # Test simple visualization
        fig = tree.create_hierarchical_tree('pyramid')
        print("✅ Pyramid tree created successfully")
        
        return tree, fig
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def demonstrate_biore_brand_tree():
    """Demonstrate all visualization types"""
    
    print("🚀 Creating Bioré Brand Tree Visualizations...")
    print("=" * 50)
    
    # Initialize the brand tree
    tree = BioreInteractiveBrandTree()
    
    # 1. Circular Network Tree
    print("📊 Creating Circular Network Tree...")
    fig_circular = tree.create_hierarchical_tree('circular')
    fig_circular.show()
    
    # 2. Pyramid Network Tree  
    print("🔺 Creating Pyramid Network Tree...")
    fig_pyramid = tree.create_hierarchical_tree('pyramid')
    fig_pyramid.show()
    
    # 3. Sunburst Chart
    print("☀️ Creating Sunburst Chart...")
    fig_sunburst = tree.create_sunburst_chart()
    fig_sunburst.show()
    
    # 4. Treemap Chart
    print("🗺️ Creating Treemap Chart...")
    fig_treemap = tree.create_treemap_chart()
    fig_treemap.show()
    
    # 5. Comprehensive Dashboard
    print("📋 Creating Comprehensive Dashboard...")
    fig_dashboard = tree.create_dashboard()
    fig_dashboard.show()
    
    # 6. Export data
    print("💾 Exporting brand tree data...")
    export_data, filename = tree.export_brand_tree_data()
    
    print("\n✅ All visualizations created successfully!")
    print(f"📁 Data exported to: {filename}")
    
    return tree, export_data

# Run the demonstration
if __name__ == "__main__":
    print("🚀 Starting Bioré Brand Tree Analysis...")
    
    # First run a simple test
    print("\n🧪 Running compatibility test...")
    test_tree, test_fig = test_simple_tree()
    
    if test_tree and test_fig:
        print("✅ Basic functionality working!")
        
        # Show the test visualization
        test_fig.show()
        
        # Ask user if they want to continue with full demo
        try:
            user_input = input("\n🎯 Run full demonstration? (y/n): ").lower().strip()
            if user_input in ['y', 'yes']:
                # Create all brand tree visualizations
                brand_tree, export_data = demonstrate_biore_brand_tree()
                
                # Print summary
                print("\n📊 BRAND TREE SUMMARY")
                print("=" * 30)
                print(f"Brand: {export_data['brand']}")
                print(f"Total Categories: {export_data['total_categories']}")
                print(f"Total Products: {export_data['total_products']}")
                
                print("\n📋 CATEGORY BREAKDOWN:")
                for cat, data in export_data['hierarchy']['level_2'].items():
                    print(f"• {cat}: {data['product_count']} products")
            else:
                print("✅ Test completed successfully!")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
        except:
            # If input fails, just run the test
            print("✅ Test completed successfully!")
            
    else:
        print("❌ Test failed. Please check the error messages above.")