# backend/retrain_with_city_features.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
import xgboost as xgb
import pickle
import os
from services.city_features import city_feature_service

def add_city_features_to_dataset():
    """Add city-specific features to your training dataset"""
    print("🔄 Adding city features to dataset...")
    
    # Load your existing dataset
    df = pd.read_csv('datasets/processed/engineered_features.csv')
    
    if 'City' not in df.columns:
        print("❌ 'City' column not found in dataset")
        return None
    
    # Add city features for each row
    city_features_list = []
    
    for idx, row in df.iterrows():
        city_name = row['City']
        features = city_feature_service.get_city_features(city_name)
        city_features_list.append(features)
    
    # Convert to DataFrame and merge
    city_features_df = pd.DataFrame(city_features_list)
    df = pd.concat([df, city_features_df], axis=1)
    
    # Save new dataset
    output_path = 'datasets/processed/engineered_features_with_city.csv'
    df.to_csv(output_path, index=False)
    
    print(f"✅ Added {len(city_features_df.columns)} city features")
    print(f"✅ New dataset saved to: {output_path}")
    print(f"✅ Total features: {len(df.columns)}")
    
    return df

def train_new_model():
    """Train a new model with city features"""
    print("🚀 Training new model with city features...")
    
    # Load enhanced dataset
    df = pd.read_csv('datasets/processed/engineered_features_with_city.csv')
    
    # Define features and target
    exclude_cols = ['Date', 'AQI_Bucket', 'AQI_Bucket_encoded', 
                   'AQI_category', 'season', 'timestamp', 'City']
    
    feature_cols = [col for col in df.columns 
                   if col not in exclude_cols and col != 'AQI']
    
    X = df[feature_cols]
    y = df['AQI']
    
    print(f"📊 Using {len(feature_cols)} features including city data")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Train XGBoost
    print("🌳 Training XGBoost model...")
    model = xgb.XGBRegressor(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.1,
        subsample=0.8,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    from sklearn.metrics import mean_absolute_error, r2_score
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"✅ Model trained successfully!")
    print(f"   Test MAE: {mae:.2f}")
    print(f"   Test R²: {r2:.3f}")
    
    # Save model
    model_data = {
        'model': model,
        'feature_names': feature_cols,
        'model_name': 'xgboost_with_city_features',
        'training_date': pd.Timestamp.now().isoformat(),
        'performance': {'mae': mae, 'r2': r2}
    }
    
    model_path = 'static/models/aqi_model_with_city_features.pkl'
    with open(model_path, 'wb') as f:
        pickle.dump(model_data, f)
    
    print(f"💾 Model saved to: {model_path}")
    
    return model

if __name__ == "__main__":
    # 1. Enhance dataset with city features
    df = add_city_features_to_dataset()
    
    if df is not None:
        # 2. Train new model
        train_new_model()
        
        print("\n" + "="*60)
        print("✅ RETRAINING COMPLETE!")
        print("="*60)
        print("\nNext steps:")
        print("1. Update ml_integration.py to use the new model")
        print("2. Restart your Flask server")
        print("3. Test predictions for different cities")