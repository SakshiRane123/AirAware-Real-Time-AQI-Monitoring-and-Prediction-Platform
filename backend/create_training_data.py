# backend/create_training_data.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
from services.city_features import city_feature_service

def create_city_training_data():
    """Create a proper training dataset with city-specific features"""
    print("📊 Creating city-aware training dataset...")
    
    cities = ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Kolkata', 
              'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']
    
    all_data = []
    
    # Create 90 days of data (3 months) for each city
    for city in cities:
        print(f"  Processing {city}...")
        
        # Get city features
        city_features = city_feature_service.get_city_features(city)
        base_aqi = city_features.get('base_aqi', 150)
        
        # Create daily variations
        for day in range(90):
            date = datetime(2024, 1, 1) + timedelta(days=day)
            
            # Base pattern
            seasonal_factor = 1.0
            if date.month in [11, 12, 1, 2]:  # Winter - worse air quality
                seasonal_factor = 1.2
            elif date.month in [5, 6]:  # Summer - moderate
                seasonal_factor = 1.0
            elif date.month in [7, 8, 9]:  # Monsoon - better
                seasonal_factor = 0.8
            
            # Weekend effect (better on weekends)
            weekend_factor = 0.9 if date.weekday() >= 5 else 1.0
            
            # Random daily variation
            random_factor = np.random.normal(1.0, 0.1)
            
            # Calculate final AQI
            aqi = base_aqi * seasonal_factor * weekend_factor * random_factor
            aqi = max(30, min(400, aqi))  # Reasonable bounds
            
            # Create pollutants based on AQI
            pm25 = aqi * 0.7 + np.random.normal(0, 5)
            pm10 = aqi * 0.9 + np.random.normal(0, 8)
            
            # Create row with ALL features
            row = {
                # Target
                'AQI': aqi,
                
                # City identifier
                'City': city,
                
                # Basic pollutants
                'PM2.5': pm25,
                'PM10': pm10,
                'NO2': aqi * 0.3 + np.random.normal(0, 3),
                'SO2': aqi * 0.1 + np.random.normal(0, 2),
                'CO': aqi * 2.5 + np.random.normal(0, 20),
                'O3': aqi * 0.4 + np.random.normal(0, 4),
                
                # Weather
                'temperature': 20 + np.random.normal(0, 8),
                'humidity': 60 + np.random.normal(0, 15),
                'wind_speed': 10 + np.random.uniform(-5, 5),
                
                # Time features
                'year': date.year,
                'month': date.month,
                'day': date.day,
                'day_of_week': date.weekday(),
                'day_of_year': date.timetuple().tm_yday,
                
                # Add city features
                'latitude': city_features['latitude'],
                'longitude': city_features['longitude'],
                'population_millions': city_features['population_millions'],
                'is_metro': city_features['is_metro'],
                'traffic_score': city_features['traffic_score'],
                'industrial_score': city_features['industrial_score'],
                'greenery_score': city_features['greenery_score']
            }
            
            all_data.append(row)
    
    # Create DataFrame
    df = pd.DataFrame(all_data)
    
    # Save
    os.makedirs('datasets/processed', exist_ok=True)
    output_path = 'datasets/processed/city_training_data.csv'
    df.to_csv(output_path, index=False)
    
    print(f"\n✅ Created dataset with {len(df)} rows")
    print(f"✅ Cities: {len(cities)}")
    print(f"✅ Features: {len(df.columns)}")
    print(f"✅ Saved to: {output_path}")
    
    return df

if __name__ == "__main__":
    create_city_training_data()