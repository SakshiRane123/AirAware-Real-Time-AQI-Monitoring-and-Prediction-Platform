# backend/test_api.py
import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')

def test_api():
    print("Testing OpenWeather API...")
    print(f"API Key present: {'Yes' if API_KEY else 'No'}")
    
    # Test with coordinates
    test_url = "http://api.openweathermap.org/data/2.5/air_pollution"
    params = {
        'lat': 28.6139,
        'lon': 77.2090,
        'appid': API_KEY
    }
    
    try:
        response = requests.get(test_url, params=params, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        
        if response.status_code == 200:
            data = response.json()
            print("\n✅ API is working!")
            print(f"AQI: {data['list'][0]['main']['aqi']}")
            print(f"PM2.5: {data['list'][0]['components'].get('pm2_5')}")
        elif response.status_code == 401:
            print("\n❌ Invalid API Key")
        else:
            print(f"\n❌ API Error: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Request failed: {e}")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == '__main__':
    test_api()