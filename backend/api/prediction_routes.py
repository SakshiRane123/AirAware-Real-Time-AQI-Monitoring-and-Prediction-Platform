# backend/api/prediction_routes.py - FIXED VERSION
from flask import Blueprint, jsonify, request
from services.aqi_service import AQIService
from services.ml_integration import ml_service  # ✅ NEW IMPORT
from database.models import City, AQIReading, db
from datetime import datetime, timedelta

prediction_bp = Blueprint('prediction', __name__)
aqi_service = AQIService()

# In backend/api/prediction_routes.py - UPDATE
@prediction_bp.route('/<city_name>', methods=['GET'])
def get_predictions(city_name):
    """Get AQI predictions for a city using ML model"""
    try:
        days = int(request.args.get('days', 3))
        
        # 1. Get city from database
        city = City.query.filter_by(name=city_name.title()).first()
        if not city:
            city = City.query.filter(City.name.ilike(city_name)).first()
        
        if not city:
            return jsonify({
                'success': False,
                'error': f'City "{city_name}" not found'
            }), 404
        
        # 2. Get current AQI data
        current_data = aqi_service.get_current_aqi(city.name)
        if not current_data:
            print(f"⚠️ Could not fetch current data for {city.name}")
            # Still proceed with historical data
        
        # 3. Get historical data
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=7)
        
        historical_readings = AQIReading.query.filter(
            AQIReading.city_id == city.id,
            AQIReading.recorded_at >= start_date
        ).order_by(AQIReading.recorded_at.asc()).all()
        
        historical_data = []
        for reading in historical_readings:
            historical_data.append({
                'date': reading.recorded_at,
                'aqi': reading.aqi,
                'pm25': reading.pm25,
                'pm10': reading.pm10
            })
        
        # 4. Use ML service with CITY NAME
        print(f"🔮 Making ML predictions for {city.name}...")
        result = ml_service.predict_future_aqi(
            current_data=current_data or {},
            historical_data=historical_data,
            days=days,
            city_name=city.name  # PASS CITY NAME HERE!
        )
        
        # 5. Format response
        response = {
            'success': result['success'],
            'city': {
                'name': city.name,
                'state': city.state,
                'country': city.country
            },
            'model_used': result['model_used'],
            'predictions': result['predictions'],
            'timestamp': result['timestamp'],
            'note': 'City-specific predictions enabled'
        }
        
        # Add current AQI if available
        if current_data:
            response['current_aqi'] = current_data['aqi']
            response['current_category'] = aqi_service.get_aqi_category(current_data['aqi'])
        
        print(f"✅ Generated {len(result['predictions'])} predictions for {city.name}")
        for pred in result['predictions'][:2]:  # Show first 2 predictions
            print(f"   Day {pred['day']}: {pred['predicted_aqi']} AQI")
        
        return jsonify(response)
        
    except Exception as e:
        print(f"❌ Prediction route error: {e}")
        
        # Still return something useful
        return jsonify({
            'success': False,
            'error': str(e),
            'city': city_name,
            'predictions': ml_service.get_city_fallback_predictions(3, city_name)['predictions']
        }), 500