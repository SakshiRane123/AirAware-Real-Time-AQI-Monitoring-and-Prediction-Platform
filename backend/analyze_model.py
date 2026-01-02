# backend/analyze_model.py
import pickle
import os

def analyze_model():
    model_path = 'static/models/aqi_model_all_latest.pkl'
    
    if not os.path.exists(model_path):
        print(f"❌ Model not found at: {model_path}")
        return
    
    print("🔍 Analyzing ML Model...")
    print("="*60)
    
    try:
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        print(f"✅ Model loaded successfully!")
        print(f"   Model name: {model_data.get('model_name', 'Unknown')}")
        print(f"   Training date: {model_data.get('training_date', 'Unknown')}")
        print(f"   City: {model_data.get('city', 'All cities')}")
        
        features = model_data.get('feature_names', [])
        print(f"\n📊 Feature Analysis:")
        print(f"   Total features: {len(features)}")
        
        # Check for city features
        city_features = [f for f in features if f.startswith('city_')]
        print(f"   City features found: {len(city_features)}")
        
        if city_features:
            print("\n🏙️  City Features Found:")
            for i, feature in enumerate(city_features[:10], 1):
                city_name = feature.replace('city_', '').replace('_', ' ')
                print(f"   {i:2d}. {city_name}")
            if len(city_features) > 10:
                print(f"   ... and {len(city_features) - 10} more")
        else:
            print("\n❌ NO CITY FEATURES FOUND!")
            print("   The model cannot distinguish between cities.")
            
        # Check other important features
        print(f"\n🔧 Other Important Features:")
        pollutant_features = [f for f in features if any(p in f for p in ['PM', 'NO', 'SO', 'CO', 'O3'])]
        print(f"   Pollutant features: {len(pollutant_features)}")
        
        time_features = [f for f in features if any(t in f for t in ['month', 'day', 'hour', 'week', 'year'])]
        print(f"   Time features: {len(time_features)}")
        
        # Show sample features
        print(f"\n📝 Sample Features (first 20):")
        for i, feature in enumerate(features[:20], 1):
            print(f"   {i:2d}. {feature}")
            
    except Exception as e:
        print(f"❌ Error analyzing model: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    analyze_model()