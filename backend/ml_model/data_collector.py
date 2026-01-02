# backend/ml_model/data_collector.py
import requests
import pandas as pd
import time
from datetime import datetime
import json

class DataCollector:
    def __init__(self):
        self.openweather_api_key = "YOUR_API_KEY"
        self.waqi_api_key = "YOUR_WAQI_KEY"
        self.cities = [
            "Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata",
            "Hyderabad", "Pune", "Ahmedabad", "Jaipur", "Lucknow"
        ]
        
    def fetch_aqi_data(self, city):
        """Fetch AQI data from multiple sources"""
        data_sources = []
        
        # Try OpenWeatherMap
        try:
            owm_data = self.fetch_openweather_aqi(city)
            if owm_data:
                data_sources.append(('openweather', owm_data))
        except:
            pass
            
        # Try WAQI
        try:
            waqi_data = self.fetch_waqi_aqi(city)
            if waqi_data:
                data_sources.append(('waqi', waqi_data))
        except:
            pass
            
        return data_sources
    
    def fetch_openweather_aqi(self, city):
        url = f"http://api.openweathermap.org/data/2.5/air_pollution"
        params = {
            'q': f"{city},IN",
            'appid': self.openweather_api_key
        }
        
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            
            # Extract components
            components = data['list'][0]['components']
            
            return {
                'aqi': self.calculate_aqi_from_components(components),
                'pm25': components.get('pm2_5'),
                'pm10': components.get('pm10'),
                'o3': components.get('o3'),
                'no2': components.get('no2'),
                'so2': components.get('so2'),
                'co': components.get('co'),
                'timestamp': datetime.utcnow().isoformat(),
                'source': 'openweather'
            }
        return None
    
    def fetch_waqi_aqi(self, city):
        """Fetch from WAQI API"""
        url = f"https://api.waqi.info/feed/{city}/"
        params = {'token': self.waqi_api_key}
        
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            
            return {
                'aqi': data['data']['aqi'],
                'pm25': data['data']['iaqi'].get('pm25', {}).get('v'),
                'pm10': data['data']['iaqi'].get('pm10', {}).get('v'),
                'o3': data['data']['iaqi'].get('o3', {}).get('v'),
                'no2': data['data']['iaqi'].get('no2', {}).get('v'),
                'so2': data['data']['iaqi'].get('so2', {}).get('v'),
                'timestamp': datetime.utcnow().isoformat(),
                'source': 'waqi'
            }
        return None
    
    def calculate_aqi_from_components(self, components):
        """Calculate AQI from pollutant concentrations"""
        # Simplified AQI calculation
        pm25 = components.get('pm2_5', 0)
        
        # AQI formula (simplified)
        if pm25 <= 12:
            aqi = (50/12) * pm25
        elif pm25 <= 35.4:
            aqi = 50 + (50/(35.4-12)) * (pm25 - 12)
        elif pm25 <= 55.4:
            aqi = 100 + (50/(55.4-35.4)) * (pm25 - 35.4)
        elif pm25 <= 150.4:
            aqi = 150 + (100/(150.4-55.4)) * (pm25 - 55.4)
        else:
            aqi = 300
            
        return int(aqi)
    
    def collect_daily_data(self):
        """Collect data for all cities once per hour"""
        all_data = []
        
        for city in self.cities:
            print(f"Collecting data for {city}...")
            
            data_sources = self.fetch_aqi_data(city)
            
            for source_name, data in data_sources:
                data['city'] = city
                all_data.append(data)
                
            time.sleep(2)  # Avoid rate limiting
            
        # Save to CSV
        df = pd.DataFrame(all_data)
        filename = f"datasets/raw/aqi_data_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        df.to_csv(filename, index=False)
        
        print(f"Data saved to {filename}")
        return df