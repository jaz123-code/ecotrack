# app/services/community_features.py
from app.models.user import User, UserActivity
from collections import defaultdict
import numpy as np

class CommunityFeatures:
    """Community and social features for EcoTrack"""
    
    def __init__(self):
        self.leaderboard_size = 10
    
    def get_community_stats(self):
        """Get overall community statistics"""
        total_users = User.query.count()
        total_activities = UserActivity.query.count()
        total_emissions = db.session.query(db.func.sum(UserActivity.carbon_emission)).scalar() or 0
        
        # Average emissions per user
        avg_emissions = total_emissions / total_users if total_users > 0 else 0
        
        return {
            'total_users': total_users,
            'total_activities': total_activities,
            'total_emissions_saved': self.calculate_emissions_saved(),
            'average_emissions_per_user': avg_emissions,
            'community_goals': self.get_community_goals()
        }
    
    def calculate_emissions_saved(self):
        """Calculate estimated emissions saved through behavior changes"""
        # This would integrate with the recommendation system
        # For now, return an estimate based on activity patterns
        activities = UserActivity.query.all()
        if not activities:
            return 0
        
        total_emissions = sum(act.carbon_emission for act in activities)
        
        # Assume 15% average reduction from recommendations
        return total_emissions * 0.15
    
    def get_leaderboard(self, period='weekly'):
        """Get user leaderboard based on sustainability score"""
        if period == 'weekly':
            start_date = datetime.utcnow() - timedelta(days=7)
            activities = UserActivity.query.filter(
                UserActivity.activity_date >= start_date
            ).all()
        else:  # all_time
            activities = UserActivity.query.all()
        
        # Calculate sustainability scores
        user_scores = defaultdict(lambda: {'emissions': 0, 'activity_count': 0})
        
        for activity in activities:
            user_scores[activity.user_id]['emissions'] += activity.carbon_emission
            user_scores[activity.user_id]['activity_count'] += 1
        
        # Convert to list and calculate scores
        leaderboard = []
        for user_id, data in user_scores.items():
            user = User.query.get(user_id)
            if user:
                # Lower emissions and more activities = better score
                score = data['activity_count'] / max(data['emissions'], 1)
                leaderboard.append({
                    'user': user.username,
                    'score': round(score, 2),
                    'emissions': data['emissions'],
                    'activities': data['activity_count']
                })
        
        # Sort by score (descending)
        leaderboard.sort(key=lambda x: x['score'], reverse=True)
        
        return leaderboard[:self.leaderboard_size]
    
    def get_community_goals(self):
        """Get community-wide sustainability goals"""
        total_users = User.query.count()
        
        goals = [
            {
                'title': 'Collective Emissions Reduction',
                'target': 1000,  # kg CO2
                'current': self.calculate_emissions_saved(),
                'unit': 'kg CO2',
                'icon': '🌍'
            },
            {
                'title': 'Active Users',
                'target': max(50, total_users * 2),  # Double the user base
                'current': total_users,
                'unit': 'users',
                'icon': '👥'
            },
            {
                'title': 'Activities Tracked',
                'target': 1000,
                'current': UserActivity.query.count(),
                'unit': 'activities',
                'icon': '📊'
            }
        ]
        
        return goals
    
    def create_sustainability_challenge(self, challenge_type, duration_days=7):
        """Create community challenges"""
        challenges = {
            'low_transportation': {
                'title': 'Low Transportation Week',
                'description': 'Reduce transportation emissions for one week',
                'goal': 'Keep transportation emissions under 5kg CO2',
                'icon': '🚗'
            },
            'plant_based': {
                'title': 'Plant-Based Challenge',
                'description': 'Try plant-based meals for reduced food emissions',
                'goal': 'Have at least 5 plant-based meals',
                'icon': '🌱'
            },
            'energy_saver': {
                'title': 'Energy Saver Week',
                'description': 'Reduce energy consumption at home',
                'goal': 'Cut energy-related emissions by 20%',
                'icon': '💡'
            }
        }
        
        challenge = challenges.get(challenge_type, {})
        challenge.update({
            'duration_days': duration_days,
            'start_date': datetime.utcnow().isoformat(),
            'end_date': (datetime.utcnow() + timedelta(days=duration_days)).isoformat(),
            'participants': 0,
            'progress': 0
        })
        
        return challenge