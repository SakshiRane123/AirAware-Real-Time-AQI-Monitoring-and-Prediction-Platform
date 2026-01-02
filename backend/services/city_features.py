# backend/services/city_features.py
import json
import os

class CityFeatureService:
    """Service to provide city-specific features for ML"""
    
    def __init__(self):
        self.city_metadata = self._load_city_metadata()
    
    def _load_city_metadata(self):
        """Load city-specific data"""
        return {
            'Delhi': {
                'latitude': 28.6139, 'longitude': 77.2090,
                'population': 16787941, 'elevation': 216,
                'is_metro': 1, 'is_capital': 1,
                'region': 'north', 'industrial_score': 0.8,
                'traffic_score': 0.9, 'greenery_score': 0.3,
                'base_aqi': 180, 'pollution_trend': 1.2
            },
            'Mumbai': {
                'latitude': 19.0760, 'longitude': 72.8777,
                'population': 12442373, 'elevation': 14,
                'is_metro': 1, 'is_capital': 0,
                'region': 'west', 'industrial_score': 0.7,
                'traffic_score': 0.9, 'greenery_score': 0.4,
                'base_aqi': 160, 'pollution_trend': 1.1
            },
            'Bangalore': {
                'latitude': 12.9716, 'longitude': 77.5946,
                'population': 8443675, 'elevation': 920,
                'is_metro': 1, 'is_capital': 1,
                'region': 'south', 'industrial_score': 0.5,
                'traffic_score': 0.8, 'greenery_score': 0.6,
                'base_aqi': 120, 'pollution_trend': 1.3
            },
            'Chennai': {
                'latitude': 13.0827, 'longitude': 80.2707,
                'population': 4646732, 'elevation': 6,
                'is_metro': 1, 'is_capital': 1,
                'region': 'south', 'industrial_score': 0.6,
                'traffic_score': 0.7, 'greenery_score': 0.5,
                'base_aqi': 140, 'pollution_trend': 1.1
            },
            'Kolkata': {
                'latitude': 22.5726, 'longitude': 88.3639,
                'population': 4486679, 'elevation': 9,
                'is_metro': 1, 'is_capital': 1,
                'region': 'east', 'industrial_score': 0.7,
                'traffic_score': 0.8, 'greenery_score': 0.4,
                'base_aqi': 170, 'pollution_trend': 1.2
            },
            'Hyderabad': {
                'latitude': 17.3850, 'longitude': 78.4867,
                'population': 6809970, 'elevation': 505,
                'is_metro': 1, 'is_capital': 1,
                'region': 'south', 'industrial_score': 0.5,
                'traffic_score': 0.7, 'greenery_score': 0.5,
                'base_aqi': 130, 'pollution_trend': 1.1
            },
            'Pune': {
                'latitude': 18.5204, 'longitude': 73.8567,
                'population': 3124458, 'elevation': 560,
                'is_metro': 1, 'is_capital': 0,
                'region': 'west', 'industrial_score': 0.6,
                'traffic_score': 0.7, 'greenery_score': 0.6,
                'base_aqi': 110, 'pollution_trend': 1.0
            },
            'Ahmedabad': {
                'latitude': 23.0225, 'longitude': 72.5714,
                'population': 5570585, 'elevation': 53,
                'is_metro': 1, 'is_capital': 1,
                'region': 'west', 'industrial_score': 0.7,
                'traffic_score': 0.8, 'greenery_score': 0.4,
                'base_aqi': 150, 'pollution_trend': 1.2
            },
            'Jaipur': {
                'latitude': 26.9124, 'longitude': 75.7873,
                'population': 3073350, 'elevation': 431,
                'is_metro': 1, 'is_capital': 1,
                'region': 'north', 'industrial_score': 0.4,
                'traffic_score': 0.6, 'greenery_score': 0.5,
                'base_aqi': 125, 'pollution_trend': 1.1
            },
            'Lucknow': {
                'latitude': 26.8467, 'longitude': 80.9462,
                'population': 2815600, 'elevation': 123,
                'is_metro': 1, 'is_capital': 1,
                'region': 'north', 'industrial_score': 0.5,
                'traffic_score': 0.7, 'greenery_score': 0.5,
                'base_aqi': 165, 'pollution_trend': 1.2
            }
        }
    
    def get_city_features(self, city_name):
        """Get all features for a city"""
        city_data = self.city_metadata.get(city_name, {})
        
        if not city_data:
            # Default values for unknown cities
            return {
                'latitude': 20.0, 'longitude': 78.0,
                'population_millions': 5.0,
                'is_metro': 0, 'is_capital': 0,
                'region_north': 0, 'region_south': 0, 
                'region_east': 0, 'region_west': 0,
                'industrial_score': 0.5,
                'traffic_score': 0.5,
                'greenery_score': 0.5,
                'elevation_m': 200,
                'base_aqi': 150,
                'pollution_trend': 1.0
            }
        
        # Create feature dictionary
        features = {
            'latitude': city_data['latitude'],
            'longitude': city_data['longitude'],
            'population_millions': city_data['population'] / 1000000,
            'is_metro': city_data['is_metro'],
            'is_capital': city_data['is_capital'],
            'industrial_score': city_data['industrial_score'],
            'traffic_score': city_data['traffic_score'],
            'greenery_score': city_data['greenery_score'],
            'elevation_m': city_data['elevation'],
            'base_aqi': city_data['base_aqi'],
            'pollution_trend': city_data['pollution_trend']
        }
        
        # One-hot encode region
        features['region_north'] = 1 if city_data['region'] == 'north' else 0
        features['region_south'] = 1 if city_data['region'] == 'south' else 0
        features['region_east'] = 1 if city_data['region'] == 'east' else 0
        features['region_west'] = 1 if city_data['region'] == 'west' else 0
        
        return features

# Global instance
city_feature_service = CityFeatureService()