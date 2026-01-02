# backend/api/city_routes.py
from flask import Blueprint, jsonify, request
from database.models import City, db

city_bp = Blueprint('city', __name__)

@city_bp.route('/', methods=['GET'])
def get_all_cities():
    """Get all available cities"""
    try:
        cities = City.query.all()
        return jsonify({
            'success': True,
            'count': len(cities),
            'cities': [city.to_dict() for city in cities]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@city_bp.route('/<int:city_id>', methods=['GET'])
def get_city_by_id(city_id):
    """Get city by ID"""
    try:
        city = City.query.get(city_id)
        if not city:
            return jsonify({
                'success': False,
                'error': 'City not found'
            }), 404
        
        return jsonify({
            'success': True,
            'city': city.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@city_bp.route('/search', methods=['GET'])
def search_cities():
    """Search cities by name"""
    query = request.args.get('q', '')
    
    if not query or len(query) < 2:
        return jsonify({
            'success': False,
            'error': 'Query must be at least 2 characters'
        }), 400
    
    try:
        cities = City.query.filter(City.name.ilike(f'%{query}%')).limit(10).all()
        
        return jsonify({
            'success': True,
            'count': len(cities),
            'cities': [city.to_dict() for city in cities]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500