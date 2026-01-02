# backend/create_better_training_data.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
from services.city_features import city_feature_service

def create_better_training_data():
    """Create training data where cities MATTER a lot"""
    print("📊 Creating BETTER city-aware training dataset...")
    
    cities = ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Kolkata', 
              'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']
    
    all_data = []
    
    # City base AQIs with BIG differences
    city_base_aqi = {
        'Delhi': 180,      # Very high
        'Mumbai': 160,     # High
        'Kolkata': 170,    # High
        'Ahmedabad': 150,  # Medium-high
        'Lucknow': 165,    # High
        'Chennai': 140,    # Medium
        'Hyderabad': 130,  # Medium
        'Jaipur': 125,     # Medium-low
        'Bangalore': 120,  # Low
        'Pune': 110,       # Very low
    }
    
    # Create 180 days of data (6 months) for each city
    for city in cities:
        print(f"  Processing {city} (Base AQI: {city_base_aqi[city]})...")
        
        # Get city features
        city_features = city_feature_service.get_city_features(city)
        base_aqi = city_base_aqi[city]
        
        for day in range(180):
            date = datetime(2024, 1, 1) + timedelta(days=day)
            
            # 1. SEASONAL PATTERN (strong)
            if date.month in [11, 12, 1, 2]:  # Winter - MUCH worse
                seasonal_factor = 1.4 if city in ['Delhi', 'Lucknow'] else 1.3
            elif date.month in [3, 4, 5]:  # Summer
                seasonal_factor = 1.1
            elif date.month in [6, 7, 8, 9]:  # Monsoon - MUCH better
                seasonal_factor = 0.6 if city in ['Delhi', 'Kolkata'] else 0.7
            else:  # October
                seasonal_factor = 1.0
            
            # 2. WEEKEND EFFECT (city-specific)
            if date.weekday() >= 5:  # Weekend
                if city == 'Delhi':  # Delhi gets worse on weekends (less traffic control)
                    weekend_factor = 1.1
                elif city == 'Bangalore':  # Bangalore gets better (IT offices closed)
                    weekend_factor = 0.9
                else:
                    weekend_factor = 0.95
            else:
                weekend_factor = 1.0
            
            # 3. CITY-SPECIFIC RANDOMNESS
            if city == 'Delhi':
                # Delhi has more extreme variations
                random_factor = np.random.normal(1.0, 0.15)
            elif city == 'Pune':
                # Pune is more stable
                random_factor = np.random.normal(1.0, 0.08)
            else:
                random_factor = np.random.normal(1.0, 0.1)
            
            # 4. Calculate FINAL AQI with BIG city differences
            aqi = base_aqi * seasonal_factor * weekend_factor * random_factor
            aqi = max(30, min(400, aqi))
            
            # Create pollutants based on city's typical profile
            if city == 'Delhi':
                # Delhi: High PM2.5, high CO
                pm25 = aqi * 0.8 + np.random.normal(0, 8)
                co = aqi * 3.0 + np.random.normal(0, 30)
            elif city == 'Mumbai':
                # Mumbai: High PM10 (sea salt), moderate others
                pm10 = aqi * 1.2 + np.random.normal(0, 10)
                pm25 = aqi * 0.7 + np.random.normal(0, 6)
                co = aqi * 2.0 + np.random.normal(0, 20)
            elif city == 'Bangalore':
                # Bangalore: Moderate pollutants
                pm25 = aqi * 0.6 + np.random.normal(0, 5)
                co = aqi * 1.5 + np.random.normal(0, 15)
            elif city == 'Pune':
                # Pune: Lower pollutants
                pm25 = aqi * 0.5 + np.random.normal(0, 4)
                co = aqi * 1.2 + np.random.normal(0, 12)
            else:
                # Default
                pm25 = aqi * 0.7 + np.random.normal(0, 6)
                co = aqi * 2.0 + np.random.normal(0, 20)
            
            # Create row
            row = {
                'AQI': aqi,
                'City': city,
                'PM2.5': pm25,
                'PM10': aqi * 0.9 + np.random.normal(0, 8),
                'NO2': aqi * 0.3 + np.random.normal(0, 3),
                'SO2': aqi * 0.1 + np.random.normal(0, 2),
                'CO': co if 'co' in locals() else aqi * 2.0 + np.random.normal(0, 20),
                'O3': aqi * 0.4 + np.random.normal(0, 4),
                'temperature': 20 + np.random.normal(0, 8),
                'humidity': 60 + np.random.normal(0, 15),
                'wind_speed': 10 + np.random.uniform(-5, 5),
                'year': date.year,
                'month': date.month,
                'day': date.day,
                'day_of_week': date.weekday(),
                'day_of_year': date.timetuple().tm_yday,
                # City metadata
                'latitude': city_features['latitude'],
                'longitude': city_features['longitude'],
                'population_millions': city_features['population_millions'],
                'traffic_score': city_features['traffic_score'],
                'industrial_score': city_features['industrial_score'],
                'greenery_score': city_features['greenery_score'],
                'is_metro': city_features['is_metro'],
                'is_capital': 1 if city in ['Delhi', 'Mumbai', 'Chennai', 'Kolkata', 'Bangalore', 'Hyderabad', 'Ahmedabad', 'Jaipur', 'Lucknow'] else 0,
                'base_aqi': base_aqi  # CRITICAL: Include the base AQI as a feature!
            }
            
            all_data.append(row)
    
    # Create DataFrame
    df = pd.DataFrame(all_data)
    
    # Save
    os.makedirs('datasets/processed', exist_ok=True)
    output_path = 'datasets/processed/better_city_training_data.csv'
    df.to_csv(output_path, index=False)
    
    print(f"\n✅ Created BETTER dataset with {len(df)} rows")
    print(f"✅ Cities with BASE AQIs:")
    for city, base in city_base_aqi.items():
        city_data = df[df['City'] == city]
        avg_aqi = city_data['AQI'].mean()
        print(f"   {city:15} Base: {base:3.0f}, Actual Avg: {avg_aqi:5.1f}")
    
    print(f"✅ Delhi avg: {df[df['City']=='Delhi']['AQI'].mean():.1f}")
    print(f"✅ Pune avg:  {df[df['City']=='Pune']['AQI'].mean():.1f}")
    print(f"✅ Difference: {df[df['City']=='Delhi']['AQI'].mean() - df[df['City']=='Pune']['AQI'].mean():.1f} points")
    
    print(f"✅ Saved to: {output_path}")
    
    return df

if __name__ == "__main__":
    create_better_training_data()