# app/services/advanced_recommender.py
import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
from datetime import datetime, timedelta

class AdvancedRecommender:
    """Advanced AI recommender with behavioral analysis"""
    
    def __init__(self, user_activities):
        self.activities = user_activities
        self.df = self._prepare_analysis_dataframe()
    
    def _prepare_analysis_dataframe(self):
        """Prepare detailed dataframe for analysis"""
        data = []
        for activity in self.activities:
            data.append({
                'timestamp': activity.activity_date,
                'type': activity.activity_type,
                'emission': activity.carbon_emission,
                'description': activity.description,
                'source': activity.data_source,
                'hour': activity.activity_date.hour,
                'day_of_week': activity.activity_date.strftime('%A'),
                'is_weekend': activity.activity_date.weekday() >= 5,
                'season': self._get_season(activity.activity_date.month)
            })
        return pd.DataFrame(data)
    
    def _get_season(self, month):
        """Determine season from month"""
        if month in [12, 1, 2]:
            return 'winter'
        elif month in [3, 4, 5]:
            return 'spring'
        elif month in [6, 7, 8]:
            return 'summer'
        else:
            return 'autumn'
    
    def detect_behavioral_patterns(self):
        """Detect recurring behavioral patterns"""
        if len(self.df) < 10:
            return {"error": "Insufficient data for pattern detection"}
        
        patterns = {}
        
        # Time-based patterns
        patterns['peak_hours'] = self.df.groupby('hour')['emission'].sum().to_dict()
        patterns['weekly_pattern'] = self.df.groupby('day_of_week')['emission'].sum().to_dict()
        
        # Seasonal patterns
        patterns['seasonal'] = self.df.groupby('season')['emission'].sum().to_dict()
        
        # High-emission clusters
        high_emission_threshold = self.df['emission'].quantile(0.75)
        high_emission_activities = self.df[self.df['emission'] > high_emission_threshold]
        
        patterns['high_emission_clusters'] = {
            'count': len(high_emission_activities),
            'average_emission': high_emission_activities['emission'].mean(),
            'common_types': high_emission_activities['type'].value_counts().to_dict()
        }
        
        return patterns
    
    def generate_contextual_recommendations(self):
        """Generate recommendations based on current context"""
        current_hour = datetime.now().hour
        current_day = datetime.now().strftime('%A')
        current_season = self._get_season(datetime.now().month)
        
        recommendations = []
        
        # Time-based recommendations
        hour_emissions = self.df.groupby('hour')['emission'].sum()
        if not hour_emissions.empty:
            peak_hour = hour_emissions.idxmax()
            if current_hour == peak_hour:
                recommendations.append({
                    'type': 'timing',
                    'title': 'Peak Usage Alert',
                    'message': f'You typically have higher emissions at this time ({current_hour}:00). Consider shifting non-essential activities.',
                    'priority': 'high'
                })
        
        # Seasonal recommendations
        seasonal_advice = {
            'winter': 'Consider reducing heating usage and using warmer clothing.',
            'summer': 'Use natural ventilation instead of AC when possible.',
            'spring': 'Great time for outdoor activities with low emissions!',
            'autumn': 'Prepare for winter by improving home insulation.'
        }
        
        recommendations.append({
            'type': 'seasonal',
            'title': f'{current_season.title()} Tips',
            'message': seasonal_advice.get(current_season, ''),
            'priority': 'medium'
        })
        
        # Progressive goal setting
        weekly_avg = self.df['emission'].sum() / (len(self.df) / 7)  # Approx weekly average
        if weekly_avg > 50:
            target = weekly_avg * 0.8  # 20% reduction
            recommendations.append({
                'type': 'goal',
                'title': 'Progressive Reduction',
                'message': f'Try to reduce your weekly emissions from {weekly_avg:.1f}kg to {target:.1f}kg (20% reduction).',
                'priority': 'medium',
                'target': target
            })
        
        return recommendations
    
    def predict_impact_of_change(self, change_type, change_magnitude):
        """Predict the impact of behavioral changes"""
        baseline_emissions = self.df['emission'].sum()
        
        impact_estimates = {
            'transportation': {
                'public_transport': 0.3,  # 70% reduction
                'carpooling': 0.5,        # 50% reduction  
                'electric_vehicle': 0.4,   # 60% reduction
                'biking': 0.9             # 90% reduction
            },
            'diet': {
                'vegetarian': 0.2,        # 80% reduction
                'vegan': 0.15,            # 85% reduction
                'local_food': 0.1,        # 90% reduction
                'reduced_meat': 0.3       # 70% reduction
            },
            'energy': {
                'solar_panels': 0.6,      # 40% reduction
                'energy_efficient': 0.3,  # 70% reduction
                'renewable_energy': 0.5   # 50% reduction
            }
        }
        
        reduction_factor = impact_estimates.get(change_type, {}).get(change_magnitude, 0.1)
        predicted_savings = baseline_emissions * reduction_factor
        
        return {
            'current_emissions': baseline_emissions,
            'predicted_savings': predicted_savings,
            'reduction_percentage': reduction_factor * 100,
            'timeframe': 'annual'
        }