# app/services/carbon_intensity.py
import requests
import json
from datetime import datetime, timedelta
from app.services.cache import cached

class CarbonIntensityAPI:
    """Integration with real-time carbon intensity APIs"""
    
    def __init__(self):
        self.base_url = "https://api.electricitymap.org/v3"
        self.cache_timeout = 300  # 5 minutes
        
    @cached(timeout=300)
    def get_current_intensity(self, country_code='US'):
        """Get current carbon intensity for a country"""
        try:
            # Using a free alternative to Electricity Map
            response = requests.get(
                f"https://api.co2signal.com/v1/latest",
                params={'countryCode': country_code},
                headers={'auth-token': 'your-api-key-here'}  # You'd get this from CO2 Signal
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'carbon_intensity': data['data']['carbonIntensity'],
                    'fossil_fuel_percentage': data['data']['fossilFuelPercentage'],
                    'timestamp': datetime.utcnow().isoformat(),
                    'country': country_code
                }
        except:
            # Fallback to static data
            return self.get_static_intensity(country_code)
    
    def get_static_intensity(self, country_code):
        """Fallback static carbon intensity data"""
        intensities = {
            'US': 380,   # gCO2/kWh
            'GB': 210,   # gCO2/kWh  
            'DE': 385,   # gCO2/kWh
            'FR': 52,    # gCO2/kWh (nuclear)
            'IN': 700,   # gCO2/kWh
        }
        return {
            'carbon_intensity': intensities.get(country_code, 400),
            'fossil_fuel_percentage': 60,
            'timestamp': datetime.utcnow().isoformat(),
            'country': country_code,
            'source': 'static'
        }
    
    def get_optimal_charging_times(self, country_code='US'):
        """Suggest optimal times for high-energy activities"""
        intensity_data = self.get_current_intensity(country_code)
        
        # Simple algorithm to suggest better times
        current_hour = datetime.now().hour
        optimal_hours = []
        
        # Typically early morning has lower carbon intensity
        for hour in [2, 3, 4, 5]:
            if hour != current_hour:
                optimal_hours.append(f"{hour:02d}:00")
        
        return {
            'current_intensity': intensity_data['carbon_intensity'],
            'optimal_times': optimal_hours,
            'recommendation': self.get_intensity_recommendation(intensity_data['carbon_intensity'])
        }
    
    def get_intensity_recommendation(self, intensity):
        """Get recommendation based on carbon intensity"""
        if intensity < 200:
            return "Great time for energy-intensive activities! 🌿"
        elif intensity < 400:
            return "Moderate carbon intensity. Good time for most activities."
        else:
            return "High carbon intensity. Consider delaying energy-intensive tasks. ⚠️"

# Global instance
carbon_intensity = CarbonIntensityAPI()