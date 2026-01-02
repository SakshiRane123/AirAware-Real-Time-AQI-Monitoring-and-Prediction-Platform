# backend/database/models.py
from app import db
from datetime import datetime

class City(db.Model):
    __tablename__ = 'cities'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    state = db.Column(db.String(100))
    country = db.Column(db.String(50), default='India')
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    aqi_readings = db.relationship('AQIReading', backref='city', lazy=True, cascade='all, delete-orphan')
    predictions = db.relationship('Prediction', backref='city', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'state': self.state,
            'country': self.country,
            'latitude': self.latitude,
            'longitude': self.longitude
        }

class AQIReading(db.Model):
    __tablename__ = 'aqi_readings'
    
    id = db.Column(db.Integer, primary_key=True)
    city_id = db.Column(db.Integer, db.ForeignKey('cities.id'), nullable=False)
    
    # AQI Components
    aqi = db.Column(db.Integer)
    pm25 = db.Column(db.Float)
    pm10 = db.Column(db.Float)
    o3 = db.Column(db.Float)
    no2 = db.Column(db.Float)
    so2 = db.Column(db.Float)
    co = db.Column(db.Float)
    
    # Additional pollutants from your dataset
    nh3 = db.Column(db.Float)
    benzene = db.Column(db.Float)
    toluene = db.Column(db.Float)
    xylene = db.Column(db.Float)
    
    # Weather data
    temperature = db.Column(db.Float)
    humidity = db.Column(db.Float)
    wind_speed = db.Column(db.Float)
    
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    source = db.Column(db.String(50))
    
    def to_dict(self):
        return {
            'id': self.id,
            'city_id': self.city_id,
            'aqi': self.aqi,
            'pm25': self.pm25,
            'pm10': self.pm10,
            'o3': self.o3,
            'no2': self.no2,
            'so2': self.so2,
            'co': self.co,
            'nh3': self.nh3,
            'benzene': self.benzene,
            'toluene': self.toluene,
            'xylene': self.xylene,
            'temperature': self.temperature,
            'humidity': self.humidity,
            'wind_speed': self.wind_speed,
            'recorded_at': self.recorded_at.isoformat() if self.recorded_at else None,
            'source': self.source
        }

class Prediction(db.Model):
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    city_id = db.Column(db.Integer, db.ForeignKey('cities.id'), nullable=False)
    predicted_aqi = db.Column(db.Integer)
    
    # Detailed predictions
    predicted_pm25 = db.Column(db.Float)
    predicted_pm10 = db.Column(db.Float)
    predicted_no2 = db.Column(db.Float)
    
    confidence = db.Column(db.Float)  # 0-1 confidence score
    
    # Dates
    prediction_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'city_id': self.city_id,
            'predicted_aqi': self.predicted_aqi,
            'predicted_pm25': self.predicted_pm25,
            'predicted_pm10': self.predicted_pm10,
            'predicted_no2': self.predicted_no2,
            'confidence': self.confidence,
            'prediction_date': self.prediction_date.strftime('%Y-%m-%d') if self.prediction_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class AlertSubscription(db.Model):
    __tablename__ = 'alert_subscriptions'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    city_id = db.Column(db.Integer, db.ForeignKey('cities.id'), nullable=False)
    threshold_aqi = db.Column(db.Integer, default=200)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_alert_sent = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'city_id': self.city_id,
            'threshold_aqi': self.threshold_aqi,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_alert_sent': self.last_alert_sent.isoformat() if self.last_alert_sent else None
        }