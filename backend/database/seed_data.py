# backend/database/seed_data.py
from database.models import City, db
from datetime import datetime

def seed_initial_data():
    """Seed initial cities data"""
    
    # Check if cities already exist
    if City.query.first() is not None:
        print("Cities already seeded.")
        return
    
    # Major Indian cities with coordinates
    indian_cities = [
        {'name': 'Delhi', 'state': 'Delhi', 'latitude': 28.6139, 'longitude': 77.2090},
        {'name': 'Mumbai', 'state': 'Maharashtra', 'latitude': 19.0760, 'longitude': 72.8777},
        {'name': 'Bangalore', 'state': 'Karnataka', 'latitude': 12.9716, 'longitude': 77.5946},
        {'name': 'Chennai', 'state': 'Tamil Nadu', 'latitude': 13.0827, 'longitude': 80.2707},
        {'name': 'Kolkata', 'state': 'West Bengal', 'latitude': 22.5726, 'longitude': 88.3639},
        {'name': 'Hyderabad', 'state': 'Telangana', 'latitude': 17.3850, 'longitude': 78.4867},
        {'name': 'Ahmedabad', 'state': 'Gujarat', 'latitude': 23.0225, 'longitude': 72.5714},
        {'name': 'Pune', 'state': 'Maharashtra', 'latitude': 18.5204, 'longitude': 73.8567},
        {'name': 'Jaipur', 'state': 'Rajasthan', 'latitude': 26.9124, 'longitude': 75.7873},
        {'name': 'Lucknow', 'state': 'Uttar Pradesh', 'latitude': 26.8467, 'longitude': 80.9462},
        {'name': 'Kanpur', 'state': 'Uttar Pradesh', 'latitude': 26.4499, 'longitude': 80.3319},
        {'name': 'Nagpur', 'state': 'Maharashtra', 'latitude': 21.1458, 'longitude': 79.0882},
        {'name': 'Indore', 'state': 'Madhya Pradesh', 'latitude': 22.7196, 'longitude': 75.8577},
        {'name': 'Thane', 'state': 'Maharashtra', 'latitude': 19.2183, 'longitude': 72.9781},
        {'name': 'Bhopal', 'state': 'Madhya Pradesh', 'latitude': 23.2599, 'longitude': 77.4126},
        {'name': 'Visakhapatnam', 'state': 'Andhra Pradesh', 'latitude': 17.6868, 'longitude': 83.2185},
        {'name': 'Patna', 'state': 'Bihar', 'latitude': 25.5941, 'longitude': 85.1376},
        {'name': 'Vadodara', 'state': 'Gujarat', 'latitude': 22.3072, 'longitude': 73.1812},
        {'name': 'Ghaziabad', 'state': 'Uttar Pradesh', 'latitude': 28.6692, 'longitude': 77.4538},
        {'name': 'Ludhiana', 'state': 'Punjab', 'latitude': 30.9010, 'longitude': 75.8573}
    ]
    
    # Add cities to database
    for city_data in indian_cities:
        city = City(
            name=city_data['name'],
            state=city_data['state'],
            country='India',
            latitude=city_data['latitude'],
            longitude=city_data['longitude']
        )
        db.session.add(city)
    
    try:
        db.session.commit()
        print(f"Successfully seeded {len(indian_cities)} cities.")
    except Exception as e:
        db.session.rollback()
        print(f"Error seeding cities: {e}")