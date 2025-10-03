import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd

class MLRecommender:
    """Machine learning-based recommendation system"""
    
    def __init__(self, user_activities, all_activities=None):
        self.user_activities = user_activities
        self.all_activities = all_activities or []
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
    
    def extract_activity_features(self):
        """Extract features from activity descriptions"""
        descriptions = [act.description for act in self.user_activities if act.description]
        
        if len(descriptions) < 3:
            return None, None
        
        try:
            # Create TF-IDF features
            tfidf_matrix = self.vectorizer.fit_transform(descriptions)
            return tfidf_matrix, descriptions
        except:
            return None, None
    
    def find_similar_activities(self, target_description, n_recommendations=5):
        """Find similar activities using cosine similarity"""
        tfidf_matrix, descriptions = self.extract_activity_features()
        
        if tfidf_matrix is None:
            return []
        
        # Vectorize target description
        target_vector = self.vectorizer.transform([target_description])
        
        # Calculate similarities
        similarities = cosine_similarity(target_vector, tfidf_matrix).flatten()
        
        # Get top similar activities
        similar_indices = similarities.argsort()[-n_recommendations:][::-1]
        
        recommendations = []
        for idx in similar_indices:
            if similarities[idx] > 0.1:  # Minimum similarity threshold
                activity = self.user_activities[idx]
                recommendations.append({
                    'activity': activity,
                    'similarity': float(similarities[idx]),
                    'description': descriptions[idx]
                })
        
        return recommendations
    
    def cluster_activities(self, n_clusters=3):
        """Cluster activities to find patterns"""
        tfidf_matrix, descriptions = self.extract_activity_features()
        
        if tfidf_matrix is None or len(descriptions) < n_clusters:
            return []
        
        # Perform K-means clustering
        kmeans = KMeans(n_clusters=min(n_clusters, len(descriptions)), random_state=42)
        clusters = kmeans.fit_predict(tfidf_matrix)
        
        # Analyze clusters
        cluster_analysis = []
        for cluster_id in range(n_clusters):
            cluster_activities = [self.user_activities[i] for i in range(len(clusters)) if clusters[i] == cluster_id]
            
            if cluster_activities:
                avg_emission = np.mean([act.carbon_emission for act in cluster_activities])
                common_types = pd.Series([act.activity_type for act in cluster_activities]).mode()
                
                cluster_analysis.append({
                    'cluster_id': cluster_id,
                    'size': len(cluster_activities),
                    'avg_emission': avg_emission,
                    'common_type': common_types.iloc[0] if not common_types.empty else 'unknown',
                    'activities': cluster_activities
                })
        
        return cluster_analysis
    
    def generate_personalized_tips(self):
        """Generate personalized tips based on activity patterns"""
        if len(self.user_activities) < 5:
            return self._get_general_tips()
        
        clusters = self.cluster_activities()
        tips = []
        
        for cluster in clusters:
            tip = self._generate_cluster_tip(cluster)
            if tip:
                tips.append(tip)
        
        # Add general tips if not enough cluster-based tips
        if len(tips) < 3:
            tips.extend(self._get_general_tips()[:3 - len(tips)])
        
        return tips[:5]  # Return top 5 tips
    
    def _generate_cluster_tip(self, cluster):
        """Generate tip for a specific cluster"""
        high_emission_threshold = 5.0  # kg per activity
        
        if cluster['avg_emission'] > high_emission_threshold:
            return {
                'type': 'reduction',
                'category': cluster['common_type'],
                'message': f"Your {cluster['common_type']} activities have high emissions. Consider alternatives.",
                'impact': 'high',
                'confidence': min(100, cluster['size'] * 10)
            }
        
        return None
    
    def _get_general_tips(self):
        """Fallback to general tips"""
        return [
            {
                'type': 'general',
                'category': 'all',
                'message': 'Track your activities regularly to get personalized insights.',
                'impact': 'medium',
                'confidence': 80
            },
            {
                'type': 'general', 
                'category': 'all',
                'message': 'Use the receipt scanner for accurate food and shopping emissions.',
                'impact': 'high',
                'confidence': 90
            }
        ]