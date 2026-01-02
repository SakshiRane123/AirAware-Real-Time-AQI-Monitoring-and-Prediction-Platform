# backend/train_city_model.py - CORRECTED VERSION
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
import xgboost as xgb
import pickle
import os
from sklearn.metrics import mean_absolute_error, r2_score

def train_city_aware_model():
    """Train a proper ML model that understands cities - CORRECTED"""
    print("="*60)
    print("🚀 TRAINING CITY-AWARE ML MODEL")
    print("="*60)
    
    # Check if dataset exists
    data_path = 'datasets/processed/city_training_data.csv'
    if not os.path.exists(data_path):
        print(f"❌ Dataset not found: {data_path}")
        print("Please run create_training_data.py first!")
        return None
    
    # Load dataset
    print(f"📊 Loading dataset from {data_path}...")
    df = pd.read_csv(data_path)
    print(f"✅ Dataset loaded: {len(df)} rows, {len(df.columns)} columns")
    
    # Show basic stats
    print(f"\n📊 Dataset Statistics:")
    print(f"   Cities: {', '.join(df['City'].unique())}")
    print(f"   AQI range: {df['AQI'].min():.1f} to {df['AQI'].max():.1f}")
    print(f"   AQI mean: {df['AQI'].mean():.1f} ± {df['AQI'].std():.1f}")
    
    # Create additional features
    print(f"\n⚙️ Creating features...")
    df['PM25_PM10_ratio'] = df['PM2.5'] / df['PM10'].replace(0, 1)
    df['pollution_index'] = (df['PM2.5'] + df['PM10'] + df['NO2']) / 3
    
    # One-hot encode city (CRITICAL for city-specific predictions)
    print(f"   Encoding cities...")
    city_dummies = pd.get_dummies(df['City'], prefix='city')
    df = pd.concat([df, city_dummies], axis=1)
    
    # Define features and target
    exclude_cols = ['City', 'AQI']
    feature_cols = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_cols]
    y = df['AQI']
    
    print(f"✅ Features created: {len(feature_cols)} total")
    print(f"   City features: {sum(1 for f in feature_cols if 'city_' in f)}")
    print(f"   Pollutant features: PM2.5, PM10, NO2, SO2, CO, O3")
    print(f"   Weather features: temperature, humidity, wind_speed")
    
    # Split data
    print(f"\n🔀 Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=True
    )
    
    print(f"   Training samples: {len(X_train)}")
    print(f"   Test samples: {len(X_test)}")
    
    # Train XGBoost WITHOUT early_stopping_rounds for cross_val_score
    print(f"\n🌳 Training XGBoost model...")
    model = xgb.XGBRegressor(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        n_jobs=-1,
        verbosity=0
    )
    
    print(f"   Fitting model...")
    model.fit(X_train, y_train)
    
    # Evaluate
    print(f"\n📊 Evaluating model...")
    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)
    
    train_mae = mean_absolute_error(y_train, y_pred_train)
    test_mae = mean_absolute_error(y_test, y_pred_test)
    train_r2 = r2_score(y_train, y_pred_train)
    test_r2 = r2_score(y_test, y_pred_test)
    
    print(f"✅ Model trained successfully!")
    print(f"\n📈 PERFORMANCE METRICS:")
    print(f"   Training MAE: {train_mae:.2f} AQI points")
    print(f"   Test MAE:     {test_mae:.2f} AQI points")
    print(f"   Training R²:  {train_r2:.3f}")
    print(f"   Test R²:      {test_r2:.3f}")
    
    # Accuracy within ±20 AQI points
    train_acc_20 = np.mean(np.abs(y_train - y_pred_train) <= 20) * 100
    test_acc_20 = np.mean(np.abs(y_test - y_pred_test) <= 20) * 100
    print(f"   Train Acc (±20): {train_acc_20:.1f}%")
    print(f"   Test Acc (±20):  {test_acc_20:.1f}%")
    
    # Feature importance
    print(f"\n📊 FEATURE IMPORTANCE (Top 15):")
    importance_df = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    for i, row in importance_df.head(15).iterrows():
        importance_percent = row['importance'] * 100
        print(f"   {row['feature']:25} {importance_percent:5.1f}%")
    
    # Check city feature importance
    city_features = [f for f in feature_cols if 'city_' in f]
    city_importance = importance_df[importance_df['feature'].isin(city_features)]
    if not city_importance.empty:
        print(f"\n📊 CITY FEATURE IMPORTANCE:")
        for _, row in city_importance.sort_values('importance', ascending=False).iterrows():
            city_name = row['feature'].replace('city_', '')
            importance_percent = row['importance'] * 100
            print(f"   {city_name:15} {importance_percent:5.1f}%")
    
    # Save model
    print(f"\n💾 Saving model...")
    model_data = {
        'model': model,
        'feature_names': feature_cols,
        'model_name': 'xgboost_city_aware',
        'training_date': pd.Timestamp.now().isoformat(),
        'performance': {
            'train_mae': train_mae,
            'test_mae': test_mae,
            'train_r2': train_r2,
            'test_r2': test_r2,
            'test_acc_20': test_acc_20
        },
        'city_encoding': True,
        'cities_trained': df['City'].unique().tolist(),
        'dataset_size': len(df),
        'features_count': len(feature_cols)
    }
    
    os.makedirs('static/models', exist_ok=True)
    model_path = 'static/models/aqi_model_city_aware.pkl'
    with open(model_path, 'wb') as f:
        pickle.dump(model_data, f)
    
    print(f"✅ Model saved to: {model_path}")
    print(f"   Model size: {len(feature_cols)} features")
    print(f"   File size: {os.path.getsize(model_path) / 1024 / 1024:.2f} MB")
    
    # Test predictions for different cities - CRITICAL TEST
    print(f"\n🧪 TESTING CITY-SPECIFIC PREDICTIONS:")
    print(f"="*50)
    
    # Create test cases with SAME pollutant values but DIFFERENT cities
    test_cases = []
    
    # Common base features (same for all cities)
    base_features = {
        'PM2.5': 45, 'PM10': 80, 'NO2': 25, 'SO2': 8, 'CO': 450, 'O3': 32,
        'temperature': 25, 'humidity': 60, 'wind_speed': 10,
        'latitude': 20, 'longitude': 78, 'population_millions': 5,
        'traffic_score': 0.5, 'industrial_score': 0.5, 'greenery_score': 0.5,
        'is_metro': 1, 'is_capital': 0,
        'PM25_PM10_ratio': 45/80, 'pollution_index': (45+80+25)/3,
        'year': 2024, 'month': 6, 'day': 15, 'day_of_week': 2, 'day_of_year': 166,
        'hour': 12
    }
    
    cities = ['Delhi', 'Mumbai', 'Pune', 'Bangalore']
    
    print(f"\n   SAME pollutant levels, DIFFERENT cities:")
    print(f"   PM2.5: 45, PM10: 80, NO2: 25 for all cities")
    print(f"   " + "-" * 40)
    
    predictions = {}
    for city in cities:
        # Create feature vector
        features = base_features.copy()
        
        # Set city-specific metadata
        if city == 'Delhi':
            features.update({
                'latitude': 28.6, 'longitude': 77.2, 'population_millions': 16.8,
                'traffic_score': 0.9, 'industrial_score': 0.8, 'greenery_score': 0.3,
                'is_capital': 1
            })
        elif city == 'Mumbai':
            features.update({
                'latitude': 19.1, 'longitude': 72.9, 'population_millions': 12.4,
                'traffic_score': 0.9, 'industrial_score': 0.7, 'greenery_score': 0.4
            })
        elif city == 'Pune':
            features.update({
                'latitude': 18.5, 'longitude': 73.9, 'population_millions': 3.1,
                'traffic_score': 0.7, 'industrial_score': 0.6, 'greenery_score': 0.6
            })
        elif city == 'Bangalore':
            features.update({
                'latitude': 13.0, 'longitude': 77.6, 'population_millions': 8.4,
                'traffic_score': 0.8, 'industrial_score': 0.5, 'greenery_score': 0.6
            })
        
        # Set city encoding (1 for this city, 0 for others)
        for city_col in city_features:
            features[city_col] = 1 if city_col == f'city_{city}' else 0
        
        test_cases.append((city, features))
    
    # Make predictions
    results = []
    for city, features in test_cases:
        # Create DataFrame with correct feature order
        features_df = pd.DataFrame([features])
        
        # Ensure all features exist
        for col in feature_cols:
            if col not in features_df.columns:
                features_df[col] = 0
        
        features_df = features_df[feature_cols]
        prediction = model.predict(features_df)[0]
        results.append((city, prediction))
        
        # Show prediction with category
        category = "Good" if prediction <= 50 else \
                  "Moderate" if prediction <= 100 else \
                  "Unhealthy" if prediction <= 150 else \
                  "Very Unhealthy" if prediction <= 200 else "Hazardous"
        
        print(f"   {city:15} → {prediction:6.1f} AQI ({category})")
        predictions[city] = prediction
    
    # Analyze results
    print(f"\n📊 ANALYSIS:")
    print(f"   Delhi ({predictions['Delhi']:.1f}) is {predictions['Delhi'] - predictions['Pune']:.1f} points higher than Pune ({predictions['Pune']:.1f})")
    print(f"   Mumbai ({predictions['Mumbai']:.1f}) is {predictions['Mumbai'] - predictions['Bangalore']:.1f} points higher than Bangalore ({predictions['Bangalore']:.1f})")
    
    # Verify they're different
    unique_predictions = len(set(round(p, 1) for _, p in results))
    print(f"\n✅ Unique predictions: {unique_predictions}/{len(cities)} cities")
    
    if unique_predictions == len(cities):
        print("🎉 SUCCESS: Model gives different predictions for different cities!")
        print("   This means the model ACTUALLY LEARNS city differences!")
    else:
        print("⚠️  WARNING: Some cities getting similar predictions")
        print("   City features might not be strong enough")
    
    print(f"\n" + "="*60)
    print("✅ TRAINING COMPLETE!")
    print("="*60)
    
    return model

if __name__ == "__main__":
    model = train_city_aware_model()
    
    if model:
        print(f"\n🎯 NEXT STEPS:")
        print(f"1. Update ml_integration.py to use the new model")
        print(f"2. Restart Flask server")
        print(f"3. Test with actual API calls")