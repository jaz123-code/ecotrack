import requests
import pandas as pd
from datetime import datetime, timedelta

class CarbonCalculator:
    """Calculate carbon emissions from various activities"""
    
    def __init__(self):
        self.emission_factors = self._load_emission_factors()
    
    def _load_emission_factors(self):
        """Load emission factors from database or API"""
        # Simplified factors - in real app, these would come from authoritative sources
        return {
            'transportation': {
                'car_gasoline': 0.192,  # kg CO2 per km
                'car_diesel': 0.171,
                'bus': 0.089,
                'train': 0.041,
                'plane': 0.255,
                'bicycle': 0.0
            },
            'energy': {
                'electricity': 0.233,  # kg CO2 per kWh (EU average)
                'natural_gas': 2.75,   # kg CO2 per m³
                'heating_oil': 3.15    # kg CO2 per liter
            },
            'food': {
                'beef': 27.0,
                'chicken': 6.9,
                'pork': 12.1,
                'fish': 6.1,
                'vegetables': 2.0,
                'fruits': 1.5
            }
        }
    
    def calculate_transportation_emission(self, distance_km, vehicle_type, passengers=1):
        """Calculate emissions from transportation"""
        if vehicle_type not in self.emission_factors['transportation']:
            raise ValueError(f"Unknown vehicle type: {vehicle_type}")
        
        factor = self.emission_factors['transportation'][vehicle_type]
        total_emission = distance_km * factor
        
        # Adjust for passenger count (for carpooling)
        if vehicle_type.startswith('car') and passengers > 1:
            total_emission /= passengers
        
        return round(total_emission, 2)
    
    def calculate_energy_emission(self, consumption, energy_type):
        """Calculate emissions from energy consumption"""
        if energy_type not in self.emission_factors['energy']:
            raise ValueError(f"Unknown energy type: {energy_type}")
        
        factor = self.emission_factors['energy'][energy_type]
        return round(consumption * factor, 2)
    
    def calculate_food_emission(self, food_type, quantity_kg):
        """Calculate emissions from food consumption"""
        if food_type not in self.emission_factors['food']:
            raise ValueError(f"Unknown food type: {food_type}")
        
        factor = self.emission_factors['food'][food_type]
        return round(quantity_kg * factor, 2)
    
    def get_personalized_recommendations(self, user_data, recent_activities):
        """Generate personalized sustainability recommendations using AI logic"""
        recommendations = []
        
        # Analyze transportation habits
        transport_emissions = sum(
            act.carbon_emission for act in recent_activities 
            if act.activity_type == 'transportation'
        )
        
        if transport_emissions > 50:  # High transportation emissions
            recommendations.append({
                'category': 'transportation',
                'title': 'Consider Public Transport',
                'description': 'Switching to public transport could reduce your emissions by 50%',
                'impact': 'high',
                'estimated_savings': transport_emissions * 0.5
            })
        
        # Analyze food habits
        food_emissions = sum(
            act.carbon_emission for act in recent_activities 
            if act.activity_type == 'food'
        )
        
        if food_emissions > 20:  # High food emissions
            recommendations.append({
                'category': 'food',
                'title': 'Try Meat-Free Days',
                'description': 'Having 2 meat-free days per week can significantly reduce your footprint',
                'impact': 'medium',
                'estimated_savings': food_emissions * 0.2
            })
        
        return recommendations
        
