# backend/check_model.py
import pickle
import os

def check_current_model():
    """Check what features your current model has"""
    model_path = 'static/models/aqi_model_all_latest.pkl'
    
    if not os.path.exists(model_path):
        print(f"❌ Model not found: {model_path}")
        return
    
    print(f"🔍 Checking current model: {model_path}")
    
    with open(model_path, 'rb') as f:
        model_data = pickle.load(f)
    
    print(f"✅ Model loaded: {model_data['model_name']}")
    print(f"📊 Features: {len(model_data['feature_names'])}")
    
    # Check for city features
    city_features = [f for f in model_data['feature_names'] if 'city' in f.lower() or 'delhi' in f.lower() or 'mumbai' in f.lower()]
    
    if city_features:
        print(f"✅ City features found: {len(city_features)}")
        print(f"   Examples: {city_features[:5]}")
    else:
        print(f"❌ NO CITY FEATURES in current model!")
        print(f"   This is why all cities get same predictions")
    
    # Show first 20 features
    print(f"\n📋 First 20 features:")
    for i, f in enumerate(model_data['feature_names'][:20]):
        print(f"   {i+1:2}. {f}")

if __name__ == "__main__":
    check_current_model()