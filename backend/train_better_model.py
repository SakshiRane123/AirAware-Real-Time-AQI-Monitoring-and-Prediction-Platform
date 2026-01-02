# backend/train_better_model.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
import xgboost as xgb
import pickle
import os
from sklearn.metrics import mean_absolute_error, r2_score

def train_better_city_model():
    """Train a model where cities REALLY matter"""
    print("="*70)
    print("🚀 TRAINING BETTER CITY-AWARE MODEL")
    print("="*70)
    
    # Load BETTER dataset
    data_path = 'datasets/processed/better_city_training_data.csv'
    if not os.path.exists(data_path):
        print(f"❌ Dataset not found: {data_path}")
        print("Please run create_better_training_data.py first!")
        return None
    
    df = pd.read_csv(data_path)
    print(f"📊 Dataset: {len(df)} rows, {len(df.columns)} columns")
    
    # Show city differences
    print(f"\n📊 CITY AQI STATISTICS:")
    cities = df['City'].unique()
    for city in cities:
        city_data = df[df['City'] == city]
        print(f"   {city:15} Mean: {city_data['AQI'].mean():6.1f}  Range: {city_data['AQI'].min():5.1f}-{city_data['AQI'].max():5.1f}")
    
    # Create features
    df['pollution_index'] = (df['PM2.5'] + df['PM10'] + df['NO2']) / 3
    df['PM25_PM10_ratio'] = df['PM2.5'] / df['PM10'].replace(0, 1)
    
    # One-hot encode cities
    city_dummies = pd.get_dummies(df['City'], prefix='city')
    df = pd.concat([df, city_dummies], axis=1)
    
    # Define features - INCLUDE base_aqi as a feature!
    exclude_cols = ['City', 'AQI']
    feature_cols = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_cols]
    y = df['AQI']
    
    print(f"\n📊 Features: {len(feature_cols)} total")
    print(f"   City features: {sum(1 for f in feature_cols if 'city_' in f)}")
    print(f"   Includes 'base_aqi': {'base_aqi' in feature_cols}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=True
    )
    
    # Train model
    print(f"\n🌳 Training model...")
    model = xgb.XGBRegressor(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred_test = model.predict(X_test)
    test_mae = mean_absolute_error(y_test, y_pred_test)
    test_r2 = r2_score(y_test, y_pred_test)
    
    print(f"✅ Model trained!")
    print(f"   Test MAE: {test_mae:.2f}")
    print(f"   Test R²:  {test_r2:.3f}")
    
    # Feature importance
    importance_df = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(f"\n📊 TOP 10 FEATURE IMPORTANCE:")
    for i, row in importance_df.head(10).iterrows():
        print(f"   {row['feature']:25} {row['importance']*100:5.1f}%")
    
    # City feature importance
    city_features = [f for f in feature_cols if 'city_' in f]
    city_imp = importance_df[importance_df['feature'].isin(city_features)]
    
    print(f"\n📊 CITY FEATURE IMPORTANCE:")
    for _, row in city_imp.sort_values('importance', ascending=False).iterrows():
        city_name = row['feature'].replace('city_', '')
        print(f"   {city_name:15} {row['importance']*100:5.1f}%")
    
    # CRITICAL TEST: Same inputs, different cities
    print(f"\n🧪 ULTIMATE TEST: Same pollution, different cities")
    print(f"="*60)
    
    # Create test cases
    base_features = {
        'PM2.5': 45, 'PM10': 80, 'NO2': 25, 'SO2': 8, 'CO': 300, 'O3': 32,
        'temperature': 25, 'humidity': 60, 'wind_speed': 10,
        'pollution_index': (45+80+25)/3, 'PM25_PM10_ratio': 45/80,
        'year': 2024, 'month': 6, 'day': 15, 'day_of_week': 2, 'day_of_year': 166,
        'latitude': 20, 'longitude': 78, 'population_millions': 5,
        'traffic_score': 0.5, 'industrial_score': 0.5, 'greenery_score': 0.5,
        'is_metro': 1, 'is_capital': 0
    }
    
    test_cities = ['Delhi', 'Mumbai', 'Pune', 'Bangalore']
    predictions = {}
    
    for city in test_cities:
        features = base_features.copy()
        
        # Set city-specific base_aqi
        city_base_aqis = {'Delhi': 180, 'Mumbai': 160, 'Pune': 110, 'Bangalore': 120}
        features['base_aqi'] = city_base_aqis.get(city, 150)
        
        # Set city encoding
        for cf in city_features:
            features[cf] = 1 if cf == f'city_{city}' else 0
        
        # Predict
        df_test = pd.DataFrame([features])
        for col in feature_cols:
            if col not in df_test.columns:
                df_test[col] = 0
        
        df_test = df_test[feature_cols]
        pred = model.predict(df_test)[0]
        predictions[city] = pred
        
        print(f"   {city:15} → {pred:6.1f} AQI")
    
    print(f"\n📊 RESULTS:")
    print(f"   Delhi - Pune difference: {predictions['Delhi'] - predictions['Pune']:.1f} points")
    print(f"   Should be around 70 points (180 vs 110 base)")
    
    if predictions['Delhi'] - predictions['Pune'] > 20:
        print(f"✅ SUCCESS: Big difference between cities!")
    else:
        print(f"❌ FAILED: Cities too similar")
    
    # Save model
    model_data = {
        'model': model,
        'feature_names': feature_cols,
        'model_name': 'xgboost_city_strong',
        'training_date': pd.Timestamp.now().isoformat(),
        'performance': {'test_mae': test_mae, 'test_r2': test_r2},
        'city_encoding': True,
        'cities_trained': df['City'].unique().tolist()
    }
    
    model_path = 'static/models/aqi_model_city_strong.pkl'
    with open(model_path, 'wb') as f:
        pickle.dump(model_data, f)
    
    print(f"\n💾 Model saved: {model_path}")
    
    return model

if __name__ == "__main__":
    train_better_city_model()