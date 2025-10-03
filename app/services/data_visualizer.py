import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import json
from datetime import datetime, timedelta

class DataVisualizer:
    """Create interactive visualizations for carbon footprint data"""
    
    def __init__(self, user_activities):
        self.user_activities = user_activities
        self.df = self._prepare_dataframe()
    
    def _prepare_dataframe(self):
        """Prepare DataFrame for visualization"""
        data = []
        for activity in self.user_activities:
            data.append({
                'date': activity.activity_date,
                'type': activity.activity_type,
                'emission': activity.carbon_emission,
                'description': activity.description,
                'source': activity.data_source
            })
        return pd.DataFrame(data)
    
    def create_daily_trend_chart(self):
        """Create daily emission trend chart"""
        if self.df.empty:
            return self._create_empty_chart("No data available")
        
        daily_emissions = self.df.groupby(self.df['date'].dt.date)['emission'].sum()
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=list(daily_emissions.index),
            y=list(daily_emissions.values),
            mode='lines+markers',
            name='Daily Emissions',
            line=dict(color='#2ecc71', width=3),
            marker=dict(size=6)
        ))
        
        # Add 7-day moving average
        if len(daily_emissions) >= 7:
            moving_avg = daily_emissions.rolling(window=7).mean()
            fig.add_trace(go.Scatter(
                x=list(moving_avg.index),
                y=list(moving_avg.values),
                mode='lines',
                name='7-Day Average',
                line=dict(color='#e74c3c', width=2, dash='dash')
            ))
        
        fig.update_layout(
            title='Daily Carbon Footprint Trend',
            xaxis_title='Date',
            yaxis_title='CO2 Emissions (kg)',
            template='plotly_white',
            height=400
        )
        
        return fig.to_json()
    
    def create_category_pie_chart(self):
        """Create pie chart of emissions by category"""
        if self.df.empty:
            return self._create_empty_chart("No data available")
        
        category_emissions = self.df.groupby('type')['emission'].sum()
        
        # Color palette
        colors = ['#2ecc71', '#3498db', '#9b59b6', '#e74c3c', '#f39c12', '#1abc9c']
        
        fig = go.Figure(data=[go.Pie(
            labels=category_emissions.index.tolist(),
            values=category_emissions.values.tolist(),
            hole=.3,
            marker=dict(colors=colors)
        )])
        
        fig.update_layout(
            title='Emissions by Category',
            template='plotly_white',
            height=400
        )
        
        return fig.to_json()
    
    def create_weekly_pattern_chart(self):
        """Create weekly pattern heatmap"""
        if self.df.empty:
            return self._create_empty_chart("No data available")
        
        # Prepare data for heatmap
        self.df['day_of_week'] = self.df['date'].dt.day_name()
        self.df['hour'] = self.df['date'].dt.hour
        
        days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        heatmap_data = self.df.groupby(['day_of_week', 'hour'])['emission'].sum().unstack(fill_value=0)
        heatmap_data = heatmap_data.reindex(days_order)
        
        fig = go.Figure(data=go.Heatmap(
            z=heatmap_data.values,
            x=heatmap_data.columns.tolist(),
            y=heatmap_data.index.tolist(),
            colorscale='Viridis',
            hoverongaps=False
        ))
        
        fig.update_layout(
            title='Weekly Emission Patterns (Heatmap)',
            xaxis_title='Hour of Day',
            yaxis_title='Day of Week',
            template='plotly_white',
            height=500
        )
        
        return fig.to_json()
    
    def create_comparison_chart(self, comparison_data=None):
        """Create comparison chart with averages"""
        if self.df.empty:
            return self._create_empty_chart("No data available")
        
        user_avg = self.df['emission'].mean()
        
        # Default comparison data (could be enhanced with real averages)
        comparison = comparison_data or {
            'National Average': 16.0,  # kg per day
            'Eco-Friendly Goal': 5.0,
            'Your Average': user_avg
        }
        
        fig = go.Figure(data=[
            go.Bar(
                x=list(comparison.keys()),
                y=list(comparison.values()),
                marker_color=['#e74c3c', '#2ecc71', '#3498db']
            )
        ])
        
        fig.update_layout(
            title='Daily Emission Comparison',
            xaxis_title='Category',
            yaxis_title='CO2 Emissions (kg per day)',
            template='plotly_white',
            height=400
        )
        
        return fig.to_json()
    
    def create_source_breakdown_chart(self):
        """Breakdown by data source (manual vs AI)"""
        if self.df.empty:
            return self._create_empty_chart("No data available")
        
        source_breakdown = self.df.groupby('source')['emission'].agg(['sum', 'count'])
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Total Emissions by Source', 'Activity Count by Source'),
            specs=[[{"type": "pie"}, {"type": "pie"}]]
        )
        
        fig.add_trace(go.Pie(
            labels=source_breakdown.index.tolist(),
            values=source_breakdown['sum'].tolist(),
            name="Emissions"
        ), 1, 1)
        
        fig.add_trace(go.Pie(
            labels=source_breakdown.index.tolist(),
            values=source_breakdown['count'].tolist(),
            name="Activities"
        ), 1, 2)
        
        fig.update_layout(
            title='Data Source Breakdown',
            template='plotly_white',
            height=400
        )
        
        return fig.to_json()
    
    def _create_empty_chart(self, message):
        """Create an empty chart with message"""
        fig = go.Figure()
        fig.add_annotation(
            text=message,
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16)
        )
        fig.update_layout(
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor='white'
        )
        return fig.to_json()