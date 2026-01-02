# backend/api/aqi_routes.py
from flask import Blueprint, jsonify, request
from services.aqi_service import AQIService
from services.health_advisory import HealthAdvisory
from database.models import City, AQIReading, db
from datetime import datetime

aqi_bp = Blueprint('aqi', __name__)
aqi_service = AQIService()
health_advisory = HealthAdvisory()

@aqi_bp.route('/current/<city_name>', methods=['GET'])
def get_current_aqi(city_name):
    """Get current AQI for a city"""
    try:
        # Find city in database
        city = City.query.filter_by(name=city_name.title()).first()
        if not city:
            # Try case-insensitive search
            city = City.query.filter(City.name.ilike(city_name)).first()
        
        if not city:
            return jsonify({
                'success': False,
                'error': f'City "{city_name}" not found in database'
            }), 404
        
        # Fetch current AQI
        aqi_data = aqi_service.get_current_aqi(city.name)
        
        if not aqi_data:
            return jsonify({
                'success': False,
                'error': 'Could not fetch AQI data from API'
            }), 503
        
        # Add city info
        aqi_data['city_info'] = city.to_dict()
        
        # Add AQI category
        aqi_data['category'] = aqi_service.get_aqi_category(aqi_data['aqi'])
        
        # Add health advisory
        aqi_data['health_advisory'] = health_advisory.get_recommendations(aqi_data['aqi'])
        
        # Save to database
        reading = AQIReading(
            city_id=city.id,
            aqi=aqi_data['aqi'],
            pm25=aqi_data['pm25'],
            pm10=aqi_data['pm10'],
            o3=aqi_data['o3'],
            no2=aqi_data['no2'],
            so2=aqi_data['so2'],
            co=aqi_data['co'],
            temperature=aqi_data['weather']['temperature'],
            humidity=aqi_data['weather']['humidity'],
            wind_speed=aqi_data['weather']['wind_speed'],
            recorded_at=datetime.utcnow(),
            source='openweather'
        )
        
        db.session.add(reading)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': aqi_data
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@aqi_bp.route('/history/<city_name>', methods=['GET'])
def get_aqi_history(city_name):
    """Get historical AQI data for a city"""
    try:
        city = City.query.filter_by(name=city_name.title()).first()
        if not city:
            city = City.query.filter(City.name.ilike(city_name)).first()
        
        if not city:
            return jsonify({
                'success': False,
                'error': f'City "{city_name}" not found'
            }), 404
        
        # Get last 7 days of data
        from datetime import datetime, timedelta
        days = int(request.args.get('days', 7))
        
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        readings = AQIReading.query.filter(
            AQIReading.city_id == city.id,
            AQIReading.recorded_at >= start_date
        ).order_by(AQIReading.recorded_at.desc()).all()
        
        # Format response
        history_data = []
        for reading in readings:
            history_data.append({
                'timestamp': reading.recorded_at.isoformat() if reading.recorded_at else None,
                'aqi': reading.aqi,
                'pm25': reading.pm25,
                'pm10': reading.pm10,
                'temperature': reading.temperature,
                'humidity': reading.humidity,
                'category': aqi_service.get_aqi_category(reading.aqi) if reading.aqi else None
            })
        
        return jsonify({
            'success': True,
            'city': city.to_dict(),
            'days': days,
            'count': len(history_data),
            'history': history_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500