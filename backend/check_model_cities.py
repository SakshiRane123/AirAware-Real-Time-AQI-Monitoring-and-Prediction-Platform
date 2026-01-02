# backend/check_model_cities.py
import pickle

with open('static/models/aqi_model_all_latest.pkl', 'rb') as f:
    model_data = pickle.load(f)

# Get all city features
city_features = [f for f in model_data['feature_names'] if f.startswith('city_')]
cities = [f.replace('city_', '').replace('_', ' ') for f in city_features]

print(f"📊 Model knows {len(city_features)} cities:")
for i, city in enumerate(sorted(cities)[:20]):  # Show first 20
    print(f"   {i+1:2}. {city}")

# Check if Pune is in the model
pune_exists = any('pune' in f.lower() for f in city_features)
print(f"\n🔍 Pune in model: {'✅ YES' if pune_exists else '❌ NO'}")

if not pune_exists:
    print("\n⚠️  Pune is NOT in your trained model!")
    print("   This is why Pune gets same predictions as Delhi")
    print("   The model was trained without Pune data")