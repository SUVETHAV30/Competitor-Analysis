import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import random
from math import pi, cos, sin

class AdvancedBrandVisualizer:
    def __init__(self):
        # Modern color palettes
        self.colors = {
            'primary': ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57'],
            'secondary': ['#FF9FF3', '#54A0FF', '#5F27CD', '#00D2D3', '#FF9F43'],
            'gradients': ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe'],
            'neutral': ['#2D3748', '#4A5568', '#718096', '#A0AEC0', '#CBD5E0'],
            'background': '#F7FAFC',
            'accent': '#E53E3E'
        }
        
        # Professional brand data (enhanced sample)
        self.sample_data = self.generate_enhanced_sample_data()
    
    def generate_enhanced_sample_data(self):
        """Generate comprehensive sample brand data for visualization"""
        brands_data = {
            'L\'Oréal Paris': {
                'category': 'Premium', 'messaging': 'Emotional', 'founded': 1909,
                'taglines': ['Because You\'re Worth It', 'Beauty for All'], 'market_share': 15.2,
                'content_volume': {'taglines': 12, 'mission': 8, 'about': 15, 'social': 45},
                'geographic_presence': {'North America': 85, 'Europe': 92, 'Asia': 78, 'Latin America': 65, 'Africa': 45},
                'brand_strength': 92, 'innovation_score': 88, 'sustainability_score': 76,
                'customer_sentiment': 8.4, 'digital_engagement': 89, 'price_tier': 3.8,
                'key_demographics': {'Gen Z': 35, 'Millennials': 40, 'Gen X': 20, 'Boomers': 5},
                'product_categories': ['Skincare', 'Makeup', 'Hair Care', 'Fragrance']
            },
            'Dove': {
                'category': 'Mass/Accessible', 'messaging': 'Emotional', 'founded': 1957,
                'taglines': ['Real Beauty', 'Love Your Curls'], 'market_share': 8.7,
                'content_volume': {'taglines': 8, 'mission': 12, 'about': 20, 'social': 38},
                'geographic_presence': {'North America': 95, 'Europe': 88, 'Asia': 72, 'Latin America': 80, 'Africa': 60},
                'brand_strength': 87, 'innovation_score': 74, 'sustainability_score': 89,
                'customer_sentiment': 8.8, 'digital_engagement': 85, 'price_tier': 2.1,
                'key_demographics': {'Gen Z': 25, 'Millennials': 35, 'Gen X': 30, 'Boomers': 10},
                'product_categories': ['Skincare', 'Body Care', 'Hair Care', 'Deodorant']
            },
            'SK-II': {
                'category': 'Luxury', 'messaging': 'Emotional', 'founded': 1980,
                'taglines': ['Change Destiny', 'Defy Age'], 'market_share': 3.2,
                'content_volume': {'taglines': 6, 'mission': 5, 'about': 8, 'social': 28},
                'geographic_presence': {'North America': 65, 'Europe': 45, 'Asia': 95, 'Latin America': 25, 'Africa': 15},
                'brand_strength': 95, 'innovation_score': 94, 'sustainability_score': 68,
                'customer_sentiment': 9.1, 'digital_engagement': 82, 'price_tier': 4.9,
                'key_demographics': {'Gen Z': 15, 'Millennials': 45, 'Gen X': 35, 'Boomers': 5},
                'product_categories': ['Skincare', 'Premium Serums']
            },
            'Neutrogena': {
                'category': 'Premium', 'messaging': 'Functional', 'founded': 1930,
                'taglines': ['Dermatologist Recommended', 'Pure & Simple'], 'market_share': 11.5,
                'content_volume': {'taglines': 10, 'mission': 6, 'about': 12, 'social': 42},
                'geographic_presence': {'North America': 90, 'Europe': 75, 'Asia': 68, 'Latin America': 70, 'Africa': 40},
                'brand_strength': 84, 'innovation_score': 91, 'sustainability_score': 72,
                'customer_sentiment': 8.2, 'digital_engagement': 78, 'price_tier': 3.2,
                'key_demographics': {'Gen Z': 30, 'Millennials': 35, 'Gen X': 25, 'Boomers': 10},
                'product_categories': ['Skincare', 'Acne Treatment', 'Sun Care']
            },
            'Bioré': {
                'category': 'Mass/Accessible', 'messaging': 'Functional', 'founded': 1980,
                'taglines': ['Deep Clean', 'Pore Perfect'], 'market_share': 5.8,
                'content_volume': {'taglines': 7, 'mission': 4, 'about': 9, 'social': 25},
                'geographic_presence': {'North America': 70, 'Europe': 55, 'Asia': 85, 'Latin America': 45, 'Africa': 30},
                'brand_strength': 76, 'innovation_score': 79, 'sustainability_score': 65,
                'customer_sentiment': 7.9, 'digital_engagement': 72, 'price_tier': 1.8,
                'key_demographics': {'Gen Z': 45, 'Millennials': 35, 'Gen X': 15, 'Boomers': 5},
                'product_categories': ['Skincare', 'Cleansers', 'Pore Strips']
            },
            'Clinique': {
                'category': 'Premium', 'messaging': 'Functional', 'founded': 1968,
                'taglines': ['Allergy Tested', 'Simple. Safe. Effective.'], 'market_share': 6.9,
                'content_volume': {'taglines': 9, 'mission': 7, 'about': 11, 'social': 35},
                'geographic_presence': {'North America': 85, 'Europe': 80, 'Asia': 70, 'Latin America': 55, 'Africa': 35},
                'brand_strength': 89, 'innovation_score': 85, 'sustainability_score': 78,
                'customer_sentiment': 8.6, 'digital_engagement': 75, 'price_tier': 4.1,
                'key_demographics': {'Gen Z': 20, 'Millennials': 30, 'Gen X': 35, 'Boomers': 15},
                'product_categories': ['Skincare', 'Makeup', 'Fragrance']
            }
        }
        return brands_data

    def create_3d_brand_positioning_sphere(self, save_path="3d_brand_positioning.html"):
        """Create a 3D sphere visualization of brand positioning"""
        
        data = []
        colors = []
        hover_texts = []
        
        for i, (brand, info) in enumerate(self.sample_data.items()):
            # Map positioning to 3D coordinates
            category_map = {'Mass/Accessible': 0.3, 'Premium': 0.7, 'Luxury': 1.0}
            messaging_map = {'Functional': 0, 'Balanced': pi/2, 'Emotional': pi}
            
            r = category_map.get(info['category'], 0.5)
            theta = messaging_map.get(info['messaging'], pi/4)
            phi = (i / len(self.sample_data)) * 2 * pi
            
            x = r * sin(theta) * cos(phi)
            y = r * sin(theta) * sin(phi)
            z = r * cos(theta)
            
            data.append([x, y, z])
            colors.append(self.colors['primary'][i % len(self.colors['primary'])])
            
            hover_text = f"""
            <b>{brand}</b><br>
            Category: {info['category']}<br>
            Messaging: {info['messaging']}<br>
            Market Share: {info['market_share']}%<br>
            Brand Strength: {info['brand_strength']}/100<br>
            Founded: {info['founded']}
            """
            hover_texts.append(hover_text)
        
        df = pd.DataFrame(data, columns=['x', 'y', 'z'])
        df['brand'] = list(self.sample_data.keys())
        df['color'] = colors
        df['size'] = [info['market_share'] * 3 for info in self.sample_data.values()]
        df['hover'] = hover_texts
        
        fig = go.Figure(data=go.Scatter3d(
            x=df['x'], y=df['y'], z=df['z'],
            mode='markers+text',
            text=df['brand'],
            textposition="top center",
            marker=dict(
                size=df['size'],
                color=df['color'],
                opacity=0.8,
                line=dict(width=2, color='white')
            ),
            hovertemplate=df['hover'] + "<extra></extra>",
            textfont=dict(size=12, color='white', family="Arial Black")
        ))
        
        # Add sphere wireframe
        u = np.linspace(0, 2 * np.pi, 20)
        v = np.linspace(0, np.pi, 20)
        x_sphere = np.outer(np.cos(u), np.sin(v))
        y_sphere = np.outer(np.sin(u), np.sin(v))
        z_sphere = np.outer(np.ones(np.size(u)), np.cos(v))
        
        fig.add_trace(go.Surface(
            x=x_sphere, y=y_sphere, z=z_sphere,
            opacity=0.1,
            colorscale='Blues',
            showscale=False,
            hoverinfo='skip'
        ))
        
        fig.update_layout(
            title={
                'text': '<b>🌐 3D Brand Positioning Universe</b><br><i>Interactive Strategic Landscape</i>',
                'x': 0.5, 'font': {'size': 24, 'color': '#2D3748'}
            },
            scene=dict(
                xaxis_title='Category Depth',
                yaxis_title='Market Position',
                zaxis_title='Messaging Height',
                bgcolor='rgba(0,0,0,0.05)',
                camera=dict(eye=dict(x=1.5, y=1.5, z=1.5))
            ),
            font=dict(family="Arial", size=12),
            paper_bgcolor='white',
            height=700
        )
        
        fig.write_html(save_path)
        print(f"✅ 3D Brand Positioning Sphere saved to: {save_path}")
        return fig
    
    def create_animated_market_evolution(self, save_path="animated_market_evolution.html"):
        """Create animated timeline of brand evolution"""
        
        # Generate time series data
        years = list(range(2018, 2025))
        brands = list(self.sample_data.keys())
        
        # Create animated data
        frames = []
        
        for year in years:
            frame_data = []
            for brand, info in self.sample_data.items():
                # Simulate growth trends
                base_share = info['market_share']
                growth_factor = 1 + (year - 2018) * random.uniform(-0.02, 0.05)
                current_share = base_share * growth_factor
                
                sentiment_factor = 1 + (year - 2018) * random.uniform(-0.01, 0.03)
                current_sentiment = min(10, info['customer_sentiment'] * sentiment_factor)
                
                frame_data.append({
                    'brand': brand,
                    'year': year,
                    'market_share': current_share,
                    'sentiment': current_sentiment,
                    'category': info['category'],
                    'brand_strength': info['brand_strength']
                })
            
            frames.append(pd.DataFrame(frame_data))
        
        # Create the animated figure
        fig = go.Figure()
        
        # Add initial frame
        initial_frame = frames[0]
        
        for i, brand in enumerate(brands):
            brand_data = initial_frame[initial_frame['brand'] == brand].iloc[0]
            
            fig.add_trace(go.Scatter(
                x=[brand_data['sentiment']],
                y=[brand_data['market_share']],
                mode='markers+text',
                text=[brand],
                textposition="top center",
                marker=dict(
                    size=brand_data['brand_strength'] / 2,
                    color=self.colors['primary'][i],
                    opacity=0.8,
                    line=dict(width=2, color='white')
                ),
                name=brand,
                hovertemplate=f"<b>{brand}</b><br>Market Share: %{{y:.1f}}%<br>Sentiment: %{{x:.1f}}/10<extra></extra>"
            ))
        
        # Create animation frames
        animation_frames = []
        for year_idx, frame in enumerate(frames):
            frame_traces = []
            for i, brand in enumerate(brands):
                brand_data = frame[frame['brand'] == brand].iloc[0]
                
                frame_traces.append(go.Scatter(
                    x=[brand_data['sentiment']],
                    y=[brand_data['market_share']],
                    mode='markers+text',
                    text=[brand],
                    textposition="top center",
                    marker=dict(
                        size=brand_data['brand_strength'] / 2,
                        color=self.colors['primary'][i],
                        opacity=0.8,
                        line=dict(width=2, color='white')
                    ),
                    name=brand
                ))
            
            animation_frames.append(go.Frame(
                data=frame_traces,
                name=str(years[year_idx])
            ))
        
        fig.frames = animation_frames
        
        # Add play button and slider
        fig.update_layout(
            title={
                'text': '<b>📈 Animated Brand Market Evolution (2018-2024)</b><br><i>Market Share vs Customer Sentiment Over Time</i>',
                'x': 0.5, 'font': {'size': 24, 'color': '#2D3748'}
            },
            xaxis_title='Customer Sentiment (1-10)',
            yaxis_title='Market Share (%)',
            updatemenus=[{
                'type': 'buttons',
                'showactive': False,
                'buttons': [
                    {
                        'label': '▶️ Play',
                        'method': 'animate',
                        'args': [None, {'frame': {'duration': 800, 'redraw': True}, 'fromcurrent': True}]
                    },
                    {
                        'label': '⏸️ Pause',
                        'method': 'animate',
                        'args': [[None], {'frame': {'duration': 0, 'redraw': False}, 'mode': 'immediate'}]
                    }
                ]
            }],
            sliders=[{
                'steps': [
                    {
                        'args': [[str(year)], {'frame': {'duration': 300, 'redraw': True}, 'mode': 'immediate'}],
                        'label': str(year),
                        'method': 'animate'
                    } for year in years
                ],
                'active': 0,
                'currentvalue': {'prefix': 'Year: '},
                'len': 0.9,
                'x': 0.1,
                'xanchor': 'left',
                'y': 0,
                'yanchor': 'top'
            }],
            plot_bgcolor='rgba(245, 247, 250, 0.8)',
            paper_bgcolor='white',
            height=600,
            font=dict(family="Arial", size=12)
        )
        
        fig.write_html(save_path)
        print(f"✅ Animated Market Evolution saved to: {save_path}")
        return fig
    
    def create_radar_brand_comparison(self, save_path="radar_brand_comparison.html"):
        """Create multi-dimensional radar chart comparison"""
        
        # Define comparison dimensions
        dimensions = [
            'Brand Strength', 'Innovation Score', 'Sustainability Score',
            'Customer Sentiment', 'Digital Engagement', 'Market Share (scaled)'
        ]
        
        fig = go.Figure()
        
        for i, (brand, info) in enumerate(self.sample_data.items()):
            
            market_share_scaled = min(100, info['market_share'] * 6)
            
            values = [
                info['brand_strength'],
                info['innovation_score'],
                info['sustainability_score'],
                info['customer_sentiment'] * 10,  # Scale to 100
                info['digital_engagement'],
                market_share_scaled
            ]
            
            fig.add_trace(go.Scatterpolar(
                r=values + [values[0]],  # Close the polygon
                theta=dimensions + [dimensions[0]],
                fill='toself',
                name=brand,
                line=dict(color=self.colors['primary'][i], width=3),
                fillcolor=f"rgba{tuple(list(px.colors.hex_to_rgb(self.colors['primary'][i])) + [0.1])}",
                hovertemplate=f"<b>{brand}</b><br>%{{theta}}: %{{r:.1f}}<extra></extra>"
            ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    tickfont=dict(size=10),
                    gridcolor='lightgray'
                ),
                angularaxis=dict(
                    tickfont=dict(size=12, color='#2D3748'),
                    gridcolor='lightgray'
                )
            ),
            title={
                'text': '<b>🕸️ Multi-Dimensional Brand Performance Radar</b><br><i>Comprehensive Competitive Analysis</i>',
                'x': 0.5, 'font': {'size': 24, 'color': '#2D3748'}
            },
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02,
                bgcolor="rgba(255, 255, 255, 0.8)",
                bordercolor="gray",
                borderwidth=1
            ),
            paper_bgcolor='white',
            height=600,
            font=dict(family="Arial", size=12)
        )
        
        fig.write_html(save_path)
        print(f"✅ Radar Brand Comparison saved to: {save_path}")
        return fig
    
    def create_sunburst_market_segments(self, save_path="sunburst_market_segments.html"):
        """Create sunburst chart for market segmentation"""
        
       
        labels = []
        parents = []
        values = []
        colors = []
        
        
        labels.append("Beauty Market")
        parents.append("")
        values.append(100)
        colors.append('#2D3748')
        
        
        categories = {}
        for brand, info in self.sample_data.items():
            category = info['category']
            if category not in categories:
                categories[category] = []
            categories[category].append((brand, info['market_share']))
        
        category_colors = {'Mass/Accessible': '#FF6B6B', 'Premium': '#4ECDC4', 'Luxury': '#45B7D1'}
        
        for category, brands in categories.items():
            labels.append(category)
            parents.append("Beauty Market")
            values.append(sum([share for _, share in brands]))
            colors.append(category_colors.get(category, '#96CEB4'))
            
            
            for brand, share in brands:
                labels.append(brand)
                parents.append(category)
                values.append(share)
                colors.append(category_colors.get(category, '#96CEB4'))
        
        fig = go.Figure(go.Sunburst(
            labels=labels,
            parents=parents,
            values=values,
            branchvalues="total",
            marker=dict(
                colors=colors,
                line=dict(color='white', width=2)
            ),
            hovertemplate='<b>%{label}</b><br>Value: %{value:.1f}%<br>Parent: %{parent}<extra></extra>',
            maxdepth=3,
        ))
        
        fig.update_layout(
            title={
                'text': '<b>☀️ Market Segmentation Sunburst</b><br><i>Hierarchical Brand Category Analysis</i>',
                'x': 0.5, 'font': {'size': 24, 'color': '#2D3748'}
            },
            font=dict(family="Arial", size=12),
            paper_bgcolor='white',
            height=600
        )
        
        fig.write_html(save_path)
        print(f"✅ Sunburst Market Segments saved to: {save_path}")
        return fig
    
    def create_geographic_heatmap(self, save_path="geographic_brand_presence.html"):
        """Create geographic presence heatmap"""
        
        
        regions = ['North America', 'Europe', 'Asia', 'Latin America', 'Africa']
        brands = list(self.sample_data.keys())
        
        heatmap_data = []
        for brand in brands:
            row = []
            for region in regions:
                presence = self.sample_data[brand]['geographic_presence'][region]
                row.append(presence)
            heatmap_data.append(row)
        
        
        annotations = []
        for i, brand in enumerate(brands):
            for j, region in enumerate(regions):
                value = heatmap_data[i][j]
                annotations.append(
                    dict(
                        x=j, y=i,
                        text=f"{value}%",
                        showarrow=False,
                        font=dict(color="white" if value > 50 else "black", size=12, family="Arial Bold")
                    )
                )
        
        fig = go.Figure(data=go.Heatmap(
            z=heatmap_data,
            x=regions,
            y=brands,
            colorscale='RdYlBu_r',
            colorbar=dict(
                title="Market Presence (%)",
                titlefont=dict(size=14),
                tickfont=dict(size=12)
            ),
            hoveronclick=False,
            hovertemplate='<b>%{y}</b><br>Region: %{x}<br>Presence: %{z}%<extra></extra>'
        ))
        
        fig.update_layout(
            title={
                'text': '<b>🗺️ Global Brand Presence Heatmap</b><br><i>Geographic Market Penetration Analysis</i>',
                'x': 0.5, 'font': {'size': 24, 'color': '#2D3748'}
            },
            xaxis_title='Geographic Regions',
            yaxis_title='Beauty Brands',
            annotations=annotations,
            plot_bgcolor='white',
            paper_bgcolor='white',
            height=500,
            font=dict(family="Arial", size=12)
        )
        
        fig.write_html(save_path)
        print(f"✅ Geographic Heatmap saved to: {save_path}")
        return fig
    
    def create_demographic_treemap(self, save_path="demographic_treemap.html"):
        """Create treemap for demographic distribution"""
        
        
        labels = []
        parents = []
        values = []
        colors = []
        
        
        labels.append("Target Demographics")
        parents.append("")
        values.append(0)  
        colors.append('#2D3748')
        
        demo_colors = {'Gen Z': '#FF6B6B', 'Millennials': '#4ECDC4', 'Gen X': '#45B7D1', 'Boomers': '#FECA57'}
        
        
        for demo in ['Gen Z', 'Millennials', 'Gen X', 'Boomers']:
            labels.append(demo)
            parents.append("Target Demographics")
            values.append(0) 
            colors.append(demo_colors[demo])
            
            # Brands within each demographic
            for brand, info in self.sample_data.items():
                demo_value = info['key_demographics'][demo]
                if demo_value > 0:
                    labels.append(f"{brand} ({demo})")
                    parents.append(demo)
                    values.append(demo_value * info['market_share'] / 100)
                    colors.append(demo_colors[demo])
        
        fig = go.Figure(go.Treemap(
            labels=labels,
            parents=parents,
            values=values,
            branchvalues="total",
            marker=dict(
                colors=colors,
                line=dict(color='white', width=2)
            ),
            hovertemplate='<b>%{label}</b><br>Value: %{value:.1f}<br>Parent: %{parent}<extra></extra>',
            textinfo="label+value+percent parent",
            textfont=dict(size=12, family="Arial Bold", color='white'),
            pathbar=dict(visible=False)
        ))
        
        fig.update_layout(
            title={
                'text': '<b>👥 Demographic Target Treemap</b><br><i>Brand Audience Segmentation Analysis</i>',
                'x': 0.5, 'font': {'size': 24, 'color': '#2D3748'}
            },
            font=dict(family="Arial", size=12),
            paper_bgcolor='white',
            height=600
        )
        
        fig.write_html(save_path)
        print(f"✅ Demographic Treemap saved to: {save_path}")
        return fig
    
    def create_comprehensive_dashboard(self, save_path="comprehensive_brand_dashboard.html"):
        """Create a comprehensive dashboard with multiple advanced visualizations"""
        
        
        fig = make_subplots(
            rows=4, cols=3,
            subplot_titles=[
                '💰 Market Share vs Brand Strength', '📊 Innovation vs Sustainability',
                '🎯 Price Positioning Analysis',
                '📈 Content Strategy Matrix', '🌍 Geographic Reach Score',
                '💭 Sentiment vs Digital Engagement',
                '👥 Demographic Distribution', '🏆 Performance Metrics',
                '📱 Digital vs Traditional Presence',
                '🔄 Brand Evolution Timeline', '⭐ Customer Loyalty Index',
                '🚀 Growth Opportunity Matrix'
            ],
            specs=[
                [{"type": "scatter"}, {"type": "scatter"}, {"type": "bar"}],
                [{"type": "scatter"}, {"type": "bar"}, {"type": "scatter"}],
                [{"type": "pie"}, {"type": "bar"}, {"type": "scatter"}],
                [{"type": "scatter"}, {"type": "scatter"}, {"type": "scatter"}]
            ],
            vertical_spacing=0.08,
            horizontal_spacing=0.08
        )
        
        brands = list(self.sample_data.keys())
        
       
        market_shares = [info['market_share'] for info in self.sample_data.values()]
        brand_strengths = [info['brand_strength'] for info in self.sample_data.values()]
        
        fig.add_trace(
            go.Scatter(
                x=brand_strengths,
                y=market_shares,
                mode='markers+text',
                text=brands,
                textposition="top center",
                marker=dict(
                    size=[ms * 3 for ms in market_shares],
                    color=self.colors['primary'][:len(brands)],
                    opacity=0.8,
                    line=dict(width=2, color='white')
                ),
                name="Market Position"
            ),
            row=1, col=1
        )
        
        
        innovation_scores = [info['innovation_score'] for info in self.sample_data.values()]
        sustainability_scores = [info['sustainability_score'] for info in self.sample_data.values()]
        
        fig.add_trace(
            go.Scatter(
                x=innovation_scores,
                y=sustainability_scores,
                mode='markers+text',
                text=brands,
                textposition="top center",
                marker=dict(
                    size=30,
                    color=self.colors['secondary'][:len(brands)],
                    opacity=0.8,
                    line=dict(width=2, color='white')
                ),
                name="Innovation vs Sustainability"
            ),
            row=1, col=2
        )
        
        # 3. Price Positioning Analysis
        price_tiers = [info['price_tier'] for info in self.sample_data.values()]
        
        fig.add_trace(
            go.Bar(
                x=brands,
                y=price_tiers,
                marker=dict(
                    color=self.colors['gradients'][:len(brands)],
                    line=dict(width=2, color='white')
                ),
                text=[f"${pt:.1f}" for pt in price_tiers],
                textposition='outside',
                name="Price Tier"
            ),
            row=1, col=3
        )
        
        
        total_content = [sum(info['content_volume'].values()) for info in self.sample_data.values()]
        