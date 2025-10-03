import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import json

class AdvancedAnalytics:
    """Advanced analytics and machine learning for carbon footprint data"""
    
    def __init__(self, user_activities):
        self.user_activities = user_activities
        self.df = self._prepare_dataframe()
    
    def _prepare_dataframe(self):
        """Convert activities to pandas DataFrame for analysis"""
        data = []
        for activity in self.user_activities:
            data.append({
                'date': activity.activity_date,
                'type': activity.activity_type,
                'emission': activity.carbon_emission,
                'description': activity.description,
                'source': activity.data_source,
                'day_of_week': activity.activity_date.strftime('%A'),
                'is_weekend': activity.activity_date.weekday() >= 5,
                'month': activity.activity_date.month,
                'hour': activity.activity_date.hour
            })
        
        return pd.DataFrame(data)
    
    def get_trend_analysis(self):
        """Analyze trends in carbon emissions over time"""
        if self.df.empty:
            return {"error": "No data available for analysis"}
        
        # Daily trends
        daily_emissions = self.df.groupby(self.df['date'].dt.date)['emission'].sum()
        
        # Weekly trends
        self.df['week'] = self.df['date'].dt.isocalendar().week
        weekly_emissions = self.df.groupby('week')['emission'].sum()
        
        # Monthly trends
        monthly_emissions = self.df.groupby(self.df['date'].dt.to_period('M'))['emission'].sum()
        
        return {
            'daily_trend': daily_emissions.to_dict(),
            'weekly_trend': weekly_emissions.to_dict(),
            'monthly_trend': monthly_emissions.to_dict(),
            'average_daily': daily_emissions.mean(),
            'trend_direction': self._calculate_trend_direction(daily_emissions)
        }
    
    def _calculate_trend_direction(self, daily_emissions):
        """Calculate whether emissions are increasing or decreasing"""
        if len(daily_emissions) < 2:
            return "stable"
        
        # Simple linear regression for trend
        days = np.array(range(len(daily_emissions))).reshape(-1, 1)
        emissions = daily_emissions.values
        
        model = LinearRegression()
        model.fit(days, emissions)
        
        slope = model.coef_[0]
        
        if slope > 0.1:
            return "increasing"
        elif slope < -0.1:
            return "decreasing"
        else:
            return "stable"
    
    def get_category_breakdown(self):
        """Break down emissions by category"""
        if self.df.empty:
            return {}
        
        category_breakdown = self.df.groupby('type')['emission'].agg(['sum', 'count', 'mean'])
        category_breakdown = category_breakdown.rename(columns={
            'sum': 'total_emissions',
            'count': 'activity_count',
            'mean': 'average_per_activity'
        })
        
        return category_breakdown.to_dict('index')
    
    def get_peak_analysis(self):
        """Identify peak emission times and patterns"""
        if self.df.empty:
            return {}
        
        # Peak days of week
        weekday_emissions = self.df.groupby('day_of_week')['emission'].sum()
        
        # Peak hours
        hour_emissions = self.df.groupby('hour')['emission'].sum()
        
        # Weekend vs weekday
        weekend_analysis = self.df.groupby('is_weekend')['emission'].agg(['sum', 'mean', 'count'])
        
        return {
            'peak_days': weekday_emissions.to_dict(),
            'peak_hours': hour_emissions.to_dict(),
            'weekend_analysis': weekend_analysis.to_dict()
        }
    
    def get_savings_recommendations(self):
        """Generate personalized savings recommendations"""
        if self.df.empty:
            return []
        
        recommendations = []
        category_breakdown = self.get_category_breakdown()
        
        # Analyze highest emission categories
        for category, data in category_breakdown.items():
            if data['total_emissions'] > 10:  # Significant emissions
                recommendation = self._generate_category_recommendation(category, data)
                if recommendation:
                    recommendations.append(recommendation)
        
        # Time-based recommendations
        peak_analysis = self.get_peak_analysis()
        if peak_analysis:
            time_recommendation = self._generate_time_recommendation(peak_analysis)
            if time_recommendation:
                recommendations.append(time_recommendation)
        
        return recommendations[:5]  # Return top 5 recommendations
    
    def _generate_category_recommendation(self, category, data):
        """Generate recommendation for a specific category"""
        recommendations_map = {
            'transportation': {
                'title': 'Consider alternative transportation',
                'description': f'Your transportation emissions are {data["total_emissions"]:.1f}kg. Try public transport or carpooling.',
                'impact': 'high',
                'savings_potential': data['total_emissions'] * 0.3
            },
            'food': {
                'title': 'Optimize your diet',
                'description': f'Food-related emissions: {data["total_emissions"]:.1f}kg. Consider plant-based options.',
                'impact': 'medium',
                'savings_potential': data['total_emissions'] * 0.2
            },
            'energy': {
                'title': 'Reduce energy consumption',
                'description': f'Energy emissions: {data["total_emissions"]:.1f}kg. Use energy-efficient appliances.',
                'impact': 'medium',
                'savings_potential': data['total_emissions'] * 0.25
            },
            'shopping': {
                'title': 'Sustainable shopping',
                'description': f'Shopping emissions: {data["total_emissions"]:.1f}kg. Choose eco-friendly products.',
                'impact': 'medium',
                'savings_potential': data['total_emissions'] * 0.15
            }
        }
        
        return recommendations_map.get(category, None)
    
    def _generate_time_recommendation(self, peak_analysis):
        """Generate time-based recommendations"""
        peak_day = max(peak_analysis['peak_days'], key=peak_analysis['peak_days'].get)
        peak_hour = max(peak_analysis['peak_hours'], key=peak_analysis['peak_hours'].get)
        
        return {
            'title': 'Peak usage awareness',
            'description': f'Your emissions peak on {peak_day}s around {peak_hour}:00. Consider shifting high-emission activities.',
            'impact': 'low',
            'savings_potential': 2.0
        }
    
    def predict_future_emissions(self, days=30):
        """Predict future emissions based on historical data"""
        if len(self.df) < 7:  # Need at least 7 days of data
            return {"error": "Insufficient data for prediction"}
        
        daily_emissions = self.df.groupby(self.df['date'].dt.date)['emission'].sum()
        
        # Prepare data for prediction
        X = np.array(range(len(daily_emissions))).reshape(-1, 1)
        y = daily_emissions.values
        
        # Train model
        model = LinearRegression()
        model.fit(X, y)
        
        # Predict next 30 days
        future_days = np.array(range(len(daily_emissions), len(daily_emissions) + days)).reshape(-1, 1)
        predictions = model.predict(future_days)
        
        # Ensure predictions are not negative
        predictions = np.maximum(predictions, 0)
        
        return {
            'predictions': predictions.tolist(),
            'total_predicted': predictions.sum(),
            'average_daily': predictions.mean(),
            'confidence': self._calculate_confidence(X, y, model)
        }
    
    def _calculate_confidence(self, X, y, model):
        """Calculate prediction confidence based on R² score"""
        from sklearn.metrics import r2_score
        predictions = model.predict(X)
        r2 = r2_score(y, predictions)
        return max(0, min(100, r2 * 100))  # Convert to percentage