# backend/app.py - FIXED VERSION WITH PROPER AQI CONVERSION
from flask import Flask, jsonify
from flask_cors import CORS
import requests
import os
import mysql.connector
from datetime import datetime, timedelta
from dotenv import load_dotenv
import random
from api.alert_routes import alert_bp
from api.auth_routes import auth_bp
load_dotenv()

app = Flask(__name__)
CORS(app)

# API Key
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'aqi_database')
}

def get_db_connection():
    """Create database connection"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"Database connection error: {err}")
        return None

def init_database():
    """Initialize database tables"""
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database")
        return
    
    cursor = conn.cursor()
    
    # Create cities table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cities (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL UNIQUE,
        state VARCHAR(100),
        country VARCHAR(50) DEFAULT 'India',
        latitude DECIMAL(10, 8),
        longitude DECIMAL(11, 8),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Create aqi_readings table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS aqi_readings (
        id INT AUTO_INCREMENT PRIMARY KEY,
        city_id INT,
        aqi INT,
        pm25 FLOAT,
        pm10 FLOAT,
        o3 FLOAT,
        no2 FLOAT,
        so2 FLOAT,
        co FLOAT,
        nh3 FLOAT,
        temperature FLOAT,
        humidity FLOAT,
        wind_speed FLOAT,
        recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        source VARCHAR(50),
        FOREIGN KEY (city_id) REFERENCES cities(id) ON DELETE CASCADE
    )
    """)
    
    # Create predictions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id INT AUTO_INCREMENT PRIMARY KEY,
        city_id INT,
        predicted_aqi INT,
        predicted_date DATE,
        confidence FLOAT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (city_id) REFERENCES cities(id) ON DELETE CASCADE
    )
    """)
    
    # Insert initial cities if not exists
    indian_cities = [
        ('Delhi', 'Delhi', 28.6139, 77.2090),
        ('Mumbai', 'Maharashtra', 19.0760, 72.8777),
        ('Bangalore', 'Karnataka', 12.9716, 77.5946),
        ('Chennai', 'Tamil Nadu', 13.0827, 80.2707),
        ('Kolkata', 'West Bengal', 22.5726, 88.3639),
        ('Hyderabad', 'Telangana', 17.3850, 78.4867),
        ('Ahmedabad', 'Gujarat', 23.0225, 72.5714),
        ('Pune', 'Maharashtra', 18.5204, 73.8567),
        ('Jaipur', 'Rajasthan', 26.9124, 75.7873),
        ('Lucknow', 'Uttar Pradesh', 26.8467, 80.9462),
        # Additional cities
        ('Amritsar', 'Punjab', 31.6340, 74.8711),
        ('Indore', 'Madhya Pradesh', 22.7196, 75.8577),
        ('Surat', 'Gujarat', 21.1458, 72.8291),
        ('Vadodara', 'Gujarat', 22.3072, 73.1812),
        ('Chandigarh', 'Chandigarh', 30.7333, 76.8277),
        ('Kochi', 'Kerala', 9.9312, 76.2673),
        ('Visakhapatnam', 'Andhra Pradesh', 17.6869, 83.2185),
        ('Nagpur', 'Maharashtra', 21.1458, 79.0882),
        ('Guwahati', 'Assam', 26.1445, 91.7362),
        ('Bhopal', 'Madhya Pradesh', 23.1815, 79.9864),
        ('Patna', 'Bihar', 25.5941, 85.1376),
        ('Ludhiana', 'Punjab', 30.9010, 75.8573),
        ('Kanpur', 'Uttar Pradesh', 26.4499, 80.3319),
        ('Varanasi', 'Uttar Pradesh', 25.3176, 82.9739),
        ('Agra', 'Uttar Pradesh', 27.1767, 78.0081)
    ]
    
    for city in indian_cities:
        cursor.execute("""
        INSERT IGNORE INTO cities (name, state, latitude, longitude) 
        VALUES (%s, %s, %s, %s)
        """, city)
    
    conn.commit()
    cursor.close()
    conn.close()
    print("✅ Database initialized successfully!")

def get_aqi_category(aqi):
    """Get AQI category and color"""
    if aqi <= 50:
        return {"category": "Good", "color": "#00E400", "level": 1}
    elif aqi <= 100:
        return {"category": "Moderate", "color": "#FFFF00", "level": 2}
    elif aqi <= 150:
        return {"category": "Unhealthy for Sensitive Groups", "color": "#FF7E00", "level": 3}
    elif aqi <= 200:
        return {"category": "Unhealthy", "color": "#FF0000", "level": 4}
    elif aqi <= 300:
        return {"category": "Very Unhealthy", "color": "#99004C", "level": 5}
    else:
        return {"category": "Hazardous", "color": "#7E0023", "level": 6}

def get_health_recommendations(aqi):
    """Get health recommendations based on AQI"""
    aqi = int(aqi)
    
    if aqi <= 50:
        return {
            'general': 'Air quality is satisfactory. Enjoy outdoor activities.',
            'children': 'Safe for all outdoor activities.',
            'elderly': 'Safe for normal activities.',
            'asthma_patients': 'Low risk. Carry inhaler as precaution.',
            'precautions': ['None needed'],
            'mask_recommended': False
        }
    elif aqi <= 100:
        return {
            'general': 'Acceptable air quality. Sensitive individuals may experience discomfort.',
            'children': 'Limit prolonged outdoor exertion.',
            'elderly': 'Take it easy during outdoor activities.',
            'asthma_patients': 'Consider reducing intense outdoor activities.',
            'precautions': ['Stay hydrated', 'Take breaks if exercising outdoors'],
            'mask_recommended': False
        }
    elif aqi <= 150:
        return {
            'general': 'Members of sensitive groups may experience health effects.',
            'children': 'Avoid prolonged outdoor activities.',
            'elderly': 'Avoid strenuous activities outdoors.',
            'asthma_patients': 'Avoid outdoor activities. Use inhaler as prescribed.',
            'precautions': ['Close windows', 'Use air purifiers', 'Avoid busy roads'],
            'mask_recommended': True
        }
    elif aqi <= 200:
        return {
            'general': 'Everyone may begin to experience health effects.',
            'children': 'Avoid all outdoor activities.',
            'elderly': 'Stay indoors as much as possible.',
            'asthma_patients': 'Stay indoors. Keep medications handy.',
            'precautions': ['Stay indoors', 'Use N95 masks if going out', 'Run air purifiers'],
            'mask_recommended': True
        }
    elif aqi <= 300:
        return {
            'general': 'Health alert: everyone may experience more serious health effects.',
            'children': 'Must stay indoors.',
            'elderly': 'Stay indoors with windows closed.',
            'asthma_patients': 'High risk. Stay indoors with air purifier.',
            'precautions': ['Avoid all outdoor activities', 'Use air purifiers', 'Wear N95 masks'],
            'mask_recommended': True
        }
    else:
        return {
            'general': 'Emergency conditions. Entire population is likely to be affected.',
            'children': 'Emergency - stay indoors at all times.',
            'elderly': 'Emergency - avoid any exposure to outdoor air.',
            'asthma_patients': 'Emergency - high risk of attacks.',
            'precautions': ['Stay indoors', 'Use air purifiers', 'Wear N95 masks if essential to go out'],
            'mask_recommended': True
        }

def calculate_standard_aqi(pm25):
    """Convert PM2.5 concentration to standard AQI (0-500)"""
    # AQI breakpoints for PM2.5 (µg/m³)
    breakpoints = [
        (0, 12.0, 0, 50),      # Good
        (12.1, 35.4, 51, 100), # Moderate
        (35.5, 55.4, 101, 150), # Unhealthy for Sensitive Groups
        (55.5, 150.4, 151, 200), # Unhealthy
        (150.5, 250.4, 201, 300), # Very Unhealthy
        (250.5, 500.4, 301, 500)  # Hazardous
    ]
    
    try:
        pm25 = float(pm25)
        
        for bp_low, bp_high, aqi_low, aqi_high in breakpoints:
            if bp_low <= pm25 <= bp_high:
                aqi = ((aqi_high - aqi_low) / (bp_high - bp_low)) * (pm25 - bp_low) + aqi_low
                return int(round(aqi))
        
        # If above 500.4, return 500
        return 500
    except:
        return 150  # Default if calculation fails

def fetch_aqi_from_openweather(city_name):
    """Fetch AQI data from OpenWeather API and convert to standard AQI"""
    try:
        if not OPENWEATHER_API_KEY or OPENWEATHER_API_KEY == 'your_api_key_here':
            print("⚠️ OpenWeather API key not configured")
            return None
        
        # Get coordinates first
        geo_url = "http://api.openweathermap.org/data/2.5/weather"
        geo_params = {
            'q': f"{city_name},IN",
            'appid': OPENWEATHER_API_KEY,
            'units': 'metric'
        }
        
        print(f"🌐 Fetching coordinates for {city_name}...")
        geo_response = requests.get(geo_url, params=geo_params, timeout=10)
        
        if geo_response.status_code != 200:
            print(f"❌ Geo API Error {geo_response.status_code}: {geo_response.text[:100]}")
            return None
        
        geo_data = geo_response.json()
        lat = geo_data['coord']['lat']
        lon = geo_data['coord']['lon']
        
        # Get AQI data
        aqi_url = "http://api.openweathermap.org/data/2.5/air_pollution"
        aqi_params = {
            'lat': lat,
            'lon': lon,
            'appid': OPENWEATHER_API_KEY
        }
        
        print("🌐 Fetching AQI data...")
        aqi_response = requests.get(aqi_url, params=aqi_params, timeout=10)
        
        if aqi_response.status_code != 200:
            print(f"❌ AQI API Error {aqi_response.status_code}: {aqi_response.text[:100]}")
            return None
        
        aqi_data = aqi_response.json()
        components = aqi_data['list'][0]['components']
        
        # Get OpenWeather AQI (1-5 scale)
        owm_aqi = aqi_data['list'][0]['main']['aqi']
        
        # Convert to standard AQI (0-500) based on PM2.5
        pm25 = components.get('pm2_5', 0)
        standard_aqi = calculate_standard_aqi(pm25)
        
        print(f"✅ OpenWeather AQI: {owm_aqi} (1=Good, 5=Very Poor)")
        print(f"✅ PM2.5: {pm25} µg/m³")
        print(f"✅ Standard AQI: {standard_aqi} (0-500 scale)")
        
        return {
            'aqi': standard_aqi,
            'openweather_aqi': owm_aqi,
            'pm25': pm25,
            'pm10': components.get('pm10'),
            'o3': components.get('o3'),
            'no2': components.get('no2'),
            'so2': components.get('so2'),
            'co': components.get('co'),
            'nh3': components.get('nh3'),
            'weather': {
                'temperature': geo_data['main']['temp'],
                'humidity': geo_data['main']['humidity'],
                'wind_speed': geo_data['wind']['speed'],
                'description': geo_data['weather'][0]['description'] if geo_data.get('weather') else 'N/A',
                'pressure': geo_data['main']['pressure']
            },
            'is_real': True
        }
    except Exception as e:
        print(f"❌ API Error: {e}")
        return None

def get_mock_aqi_data(city_name):
    """Return realistic mock AQI data for development"""
    hour = datetime.now().hour
    
    # Realistic AQI profiles for Indian cities
    city_profiles = {
        'Delhi': {'base': 280, 'variation': 100},
        'Mumbai': {'base': 160, 'variation': 60},
        'Bangalore': {'base': 100, 'variation': 40},
        'Chennai': {'base': 130, 'variation': 50},
        'Kolkata': {'base': 220, 'variation': 80},
        'Hyderabad': {'base': 120, 'variation': 45},
        'Ahmedabad': {'base': 180, 'variation': 70},
        'Pune': {'base': 110, 'variation': 35},
        'Jaipur': {'base': 170, 'variation': 65},
        'Lucknow': {'base': 250, 'variation': 90}
    }
    
    profile = city_profiles.get(city_name, {'base': 150, 'variation': 50})
    
    # Time-based variation
    if 7 <= hour <= 10 or 17 <= hour <= 20:
        aqi = profile['base'] + random.randint(20, profile['variation'])
    elif 22 <= hour or hour <= 5:
        aqi = profile['base'] - random.randint(20, profile['variation'])
    else:
        aqi = profile['base'] + random.randint(-20, 20)
    
    aqi = max(30, min(aqi, 500))  # Keep within realistic bounds
    
    return {
        'aqi': aqi,
        'pm25': round(aqi * 0.6, 2),
        'pm10': round(aqi * 0.8, 2),
        'o3': round(random.uniform(20, 80), 2),
        'no2': round(random.uniform(10, 60), 2),
        'so2': round(random.uniform(5, 30), 2),
        'co': round(random.uniform(0.5, 2.5), 2),
        'nh3': round(random.uniform(5, 25), 2),
        'weather': {
            'temperature': round(random.uniform(18, 32), 1),
            'humidity': random.randint(45, 85),
            'wind_speed': round(random.uniform(2, 12), 1),
            'description': random.choice(['Clear', 'Partly Cloudy', 'Haze', 'Smoke']),
            'pressure': random.randint(1005, 1015)
        },
        'is_real': False
    }

def get_aqi_data(city_name):
    """Get AQI data with fallback"""
    # Try OpenWeather first
    aqi_data = fetch_aqi_from_openweather(city_name)
    
    if aqi_data:
        return aqi_data
    
    # Fallback to mock data
    print(f"⚠️ Using realistic mock data for {city_name}")
    return get_mock_aqi_data(city_name)

# Initialize database on startup
init_database()

# Routes
@app.route('/')
def home():
    return jsonify({
        'message': '🌤️ AQI Prediction API',
        'status': 'running',
        'version': '1.0.0',
        'database': 'MySQL',
        'api_status': 'OpenWeather ' + ('✅ Real Data' if OPENWEATHER_API_KEY and OPENWEATHER_API_KEY != 'your_api_key_here' else '⚠️ Mock Data'),
        'endpoints': {
            '/cities': 'Get all cities',
            '/aqi/<city>': 'Get current AQI',
            '/aqi/history/<city>': 'Get historical AQI',
            '/predict/<city>': 'Get predictions',
            '/health': 'Health check'
        }
    })

@app.route('/health')
def health_check():
    conn = get_db_connection()
    if conn:
        conn.close()
        return jsonify({'status': 'healthy', 'database': 'connected'})
    return jsonify({'status': 'degraded', 'database': 'disconnected'})

@app.route('/cities')
def get_cities():
    """Get all available cities"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cities ORDER BY name")
    cities = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return jsonify({
        'success': True,
        'count': len(cities),
        'cities': cities
    })

@app.route('/aqi/<city_name>')
def get_city_aqi(city_name):
    """Get current AQI for a city - creates city if not found"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = conn.cursor(dictionary=True)
    
    # Try to find city (case-insensitive)
    cursor.execute("SELECT * FROM cities WHERE LOWER(name) = LOWER(%s)", (city_name,))
    city = cursor.fetchone()
    
    # If not found, create it
    if not city:
        print(f"⚠️  City '{city_name}' not in database, creating entry...")
        cursor.execute("""
        INSERT INTO cities (name, state, country, latitude, longitude)
        VALUES (%s, %s, %s, %s, %s)
        """, (city_name.title(), 'Unknown', 'India', 0, 0))
        conn.commit()
        
        # Get the newly created city
        cursor.execute("SELECT * FROM cities WHERE name = %s", (city_name.title(),))
        city = cursor.fetchone()
    
    # Fetch AQI data
    aqi_data = get_aqi_data(city['name'])
    
    # Save to database
    cursor.execute("""
    INSERT INTO aqi_readings 
    (city_id, aqi, pm25, pm10, o3, no2, so2, co, nh3, temperature, humidity, wind_speed, source)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        city['id'],
        aqi_data['aqi'],
        aqi_data['pm25'],
        aqi_data['pm10'],
        aqi_data['o3'],
        aqi_data['no2'],
        aqi_data['so2'],
        aqi_data['co'],
        aqi_data.get('nh3', 0),
        aqi_data['weather']['temperature'],
        aqi_data['weather']['humidity'],
        aqi_data['weather']['wind_speed'],
        'openweather' if aqi_data.get('is_real') else 'mock'
    ))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    # Prepare response
    response = {
        'success': True,
        'city': {
            'name': city['name'],
            'state': city['state'],
            'country': city['country'],
            'coordinates': {
                'latitude': city['latitude'],
                'longitude': city['longitude']
            }
        },
        'aqi': aqi_data['aqi'],
        'openweather_aqi': aqi_data.get('openweather_aqi'),
        'category': get_aqi_category(aqi_data['aqi']),
        'pollutants': {
            'pm25': aqi_data['pm25'],
            'pm10': aqi_data['pm10'],
            'o3': aqi_data['o3'],
            'no2': aqi_data['no2'],
            'so2': aqi_data['so2'],
            'co': aqi_data['co'],
            'nh3': aqi_data.get('nh3')
        },
        'weather': aqi_data['weather'],
        'health_advisory': get_health_recommendations(aqi_data['aqi']),
        'timestamp': datetime.now().isoformat(),
        'data_source': 'OpenWeather API (Real-time)' if aqi_data.get('is_real') else 'Mock Data',
        'data_quality': 'real-time' if aqi_data.get('is_real') else 'simulated'
    }
    
    return jsonify(response)

@app.route('/aqi/history/<city_name>')
def get_aqi_history(city_name):
    """Get historical AQI data for a city"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id FROM cities WHERE name = %s", (city_name,))
    city = cursor.fetchone()
    
    if not city:
        cursor.close()
        conn.close()
        return jsonify({'error': 'City not found'}), 404
    
    # Get last 7 days of data
    cursor.execute("""
    SELECT 
        DATE(recorded_at) as date,
        AVG(aqi) as avg_aqi,
        AVG(pm25) as avg_pm25,
        AVG(pm10) as avg_pm10,
        AVG(temperature) as avg_temp,
        AVG(humidity) as avg_humidity,
        COUNT(*) as readings
    FROM aqi_readings 
    WHERE city_id = %s 
    AND recorded_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
    GROUP BY DATE(recorded_at)
    ORDER BY date DESC
    """, (city['id'],))
    
    history = cursor.fetchall()
    
    # If no real data, generate mock history
    if not history:
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).date()
            mock_aqi = random.randint(100, 400)
            history.append({
                'date': date.strftime('%Y-%m-%d'),
                'avg_aqi': mock_aqi,
                'avg_pm25': round(mock_aqi * 0.6, 2),
                'avg_pm10': round(mock_aqi * 0.8, 2),
                'avg_temp': round(random.uniform(20, 30), 1),
                'avg_humidity': random.randint(50, 80),
                'readings': random.randint(1, 5)
            })
    
    cursor.close()
    conn.close()
    
    return jsonify({
        'success': True,
        'city': city_name,
        'days': 7,
        'history': history,
        'note': 'Real data' if history[0].get('readings', 0) > 0 else 'Mock data (collect more real data)'
    })

@app.route('/predict/<city_name>')
def predict_aqi(city_name):
    """Predict AQI for next 3 days USING ML - creates city if needed"""
    try:
        print(f"\n🔮 PREDICTION REQUEST FOR: {city_name}")
        print("=" * 60)
        
        # Get current AQI data
        aqi_data = get_aqi_data(city_name)
        
        # Get historical data from database
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500
        
        cursor = conn.cursor(dictionary=True)
        
        # Try to find city (case-insensitive)
        cursor.execute("SELECT id FROM cities WHERE LOWER(name) = LOWER(%s)", (city_name,))
        city = cursor.fetchone()
        
        # If not found, create it
        if not city:
            print(f"⚠️  City '{city_name}' not in database, creating entry...")
            cursor.execute("""
            INSERT INTO cities (name, state, country, latitude, longitude)
            VALUES (%s, %s, %s, %s, %s)
            """, (city_name.title(), 'Unknown', 'India', 0, 0))
            conn.commit()
            
            cursor.execute("SELECT id FROM cities WHERE name = %s", (city_name.title(),))
            city = cursor.fetchone()
        
        # Get last 7 days history
        cursor.execute("""
        SELECT recorded_at, aqi, pm25, pm10 
        FROM aqi_readings 
        WHERE city_id = %s 
        AND recorded_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        ORDER BY recorded_at ASC
        """, (city['id'],))
        
        historical_data = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Use ML service - FIXED: PASS CITY NAME!
        from services.ml_integration import ml_service
        
        current_for_ml = {
            'city': city_name,  # ADD CITY NAME HERE
            'aqi': aqi_data['aqi'],
            'pm25': aqi_data['pm25'],
            'pm10': aqi_data['pm10'],
            'o3': aqi_data['o3'],
            'no2': aqi_data['no2'],
            'so2': aqi_data['so2'],
            'co': aqi_data['co'],
            'weather': aqi_data['weather']
        }
        
        result = ml_service.predict_future_aqi(
            current_data=current_for_ml,
            historical_data=historical_data,
            days=3,
            city_name=city_name  # PASS CITY NAME EXPLICITLY
        )
        
        print(f"✅ Predictions generated for {city_name}")
        for pred in result['predictions']:
            print(f"   Day {pred['day']}: {pred['predicted_aqi']} AQI | {pred['category']}")
        
        return jsonify({
            'success': True,
            'city': city_name,
            'current_aqi': aqi_data['aqi'],
            'current_category': get_aqi_category(aqi_data['aqi']),
            'model_used': result['model_used'],
            'predictions': result['predictions'],
            'note': 'ML-based predictions' if result['model_used'] == 'xgboost_with_city' else 'Fallback predictions'
        })
        
    except Exception as e:
        print(f"❌ ML Prediction error: {e}")
        import traceback
        traceback.print_exc()
        
        # Fallback to simple predictions
        base_aqi = aqi_data['aqi'] if 'aqi_data' in locals() else 150
        predictions = [
            {'day': 1, 'date': (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'), 
             'predicted_aqi': int(base_aqi * 1.05), 'confidence': 0.7, 'category': get_aqi_category(int(base_aqi * 1.05))},
            {'day': 2, 'date': (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d'), 
             'predicted_aqi': int(base_aqi * 1.1), 'confidence': 0.6, 'category': get_aqi_category(int(base_aqi * 1.1))},
            {'day': 3, 'date': (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d'), 
             'predicted_aqi': int(base_aqi * 1.15), 'confidence': 0.5, 'category': get_aqi_category(int(base_aqi * 1.15))}
        ]
        
        return jsonify({
            'success': False,
            'city': city_name,
            'predictions': predictions,
            'model': 'Simple Trend (ML failed)',
            'error': str(e)
        })



app.register_blueprint(auth_bp)

# Register alert blueprint
app.register_blueprint(alert_bp)

print("📧 Alert System Routes Registered:")
print("  POST http://localhost:5000/api/alerts/subscribe")
print("  POST http://localhost:5000/api/alerts/unsubscribe")
print("  POST http://localhost:5000/api/alerts/send-test")



if __name__ == '__main__':
    print("=" * 50)
    print("🌤️  AQI Prediction API")
    print("=" * 50)
    print(f"Database: MySQL ({DB_CONFIG['host']})")
    print(f"OpenWeather API: {'✅ Configured' if OPENWEATHER_API_KEY and OPENWEATHER_API_KEY != 'your_api_key_here' else '⚠️ Using Mock Data'}")
    print("=" * 50)
    print("📡 Available endpoints:")
    print("  http://localhost:5000/")
    print("  http://localhost:5000/cities")
    print("  http://localhost:5000/aqi/Delhi")
    print("  http://localhost:5000/aqi/history/Delhi")
    print("  http://localhost:5000/predict/Delhi")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)