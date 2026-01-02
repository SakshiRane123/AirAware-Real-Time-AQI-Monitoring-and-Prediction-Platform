# backend/services/aqi_service.py
import requests
from datetime import datetime
from config import Config

class AQIService:
    def __init__(self):
        self.api_key = Config.OPENWEATHER_API_KEY
        self.base_url = "http://api.openweathermap.org/data/2.5"
        
    def get_current_aqi(self, city_name, country='IN'):
        """Get current AQI from OpenWeatherMap"""
        try:
            # First get coordinates
            geo_url = f"{self.base_url}/weather"
            geo_params = {
                'q': f"{city_name},{country}",
                'appid': self.api_key
            }
            
            geo_response = requests.get(geo_url, params=geo_params)
            geo_data = geo_response.json()
            
            if geo_response.status_code != 200:
                return None
            
            lat = geo_data['coord']['lat']
            lon = geo_data['coord']['lon']
            
            # Get AQI data
            aqi_url = f"{self.base_url}/air_pollution"
            aqi_params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key
            }
            
            aqi_response = requests.get(aqi_url, params=aqi_params)
            aqi_data = aqi_response.json()
            
            if aqi_response.status_code != 200:
                return None
            
            # Extract and format data
            components = aqi_data['list'][0]['components']
            main_aqi = aqi_data['list'][0]['main']['aqi']
            
            return {
                'city': city_name,
                'aqi': main_aqi,
                'pm25': components.get('pm2_5'),
                'pm10': components.get('pm10'),
                'o3': components.get('o3'),
                'no2': components.get('no2'),
                'so2': components.get('so2'),
                'co': components.get('co'),
                'timestamp': datetime.utcnow().isoformat(),
                'source': 'openweather',
                'weather': {
                    'temperature': geo_data['main']['temp'] - 273.15,  # Kelvin to Celsius
                    'humidity': geo_data['main']['humidity'],
                    'pressure': geo_data['main']['pressure'],
                    'wind_speed': geo_data['wind']['speed'],
                    'description': geo_data['weather'][0]['description']
                }
            }
            
        except Exception as e:
            print(f"Error fetching AQI for {city_name}: {e}")
            return None
    
    def get_aqi_category(self, aqi_value):
        """Convert AQI value to category"""
        if aqi_value <= 50:
            return {'category': 'Good', 'color': '#00E400', 'level': 1}
        elif aqi_value <= 100:
            return {'category': 'Moderate', 'color': '#FFFF00', 'level': 2}
        elif aqi_value <= 150:
            return {'category': 'Unhealthy for Sensitive Groups', 'color': '#FF7E00', 'level': 3}
        elif aqi_value <= 200:
            return {'category': 'Unhealthy', 'color': '#FF0000', 'level': 4}
        elif aqi_value <= 300:
            return {'category': 'Very Unhealthy', 'color': '#99004C', 'level': 5}
        else:
            return {'category': 'Hazardous', 'color': '#7E0023', 'level': 6}