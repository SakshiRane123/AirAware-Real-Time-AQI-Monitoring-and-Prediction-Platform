"""
STEP 5: AQI Predictor (NO DATA LEAKAGE VERSION)
Location: backend/ml_model/predictor.py
Purpose: Make real-time AQI predictions using trained model
"""

import pickle
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os
from typing import List, Dict, Any, Optional
import warnings
warnings.filterwarnings('ignore')

# Import your existing services
try:
    from services.aqi_service import AQIService
    from database.models import AQIReading, City, db
except ImportError:
    print("⚠️ Some imports failed - running in standalone mode")

class AQIPredictor:
    """Make AQI predictions using trained ML model (NO DATA LEAKAGE)"""
    
    def __init__(self, city_name: str = None, model_path: str = None):
        self.city_name = city_name
        self.model_path = model_path or 'static/models/aqi_model_all_latest.pkl'
        
        # Load model
        self.model_data = self._load_model()
        if self.model_data:
            self.model = self.model_data['model']
            self.feature_names = self.model_data['feature_names']
            self.scaler = self.model_data['scaler']
            print(f"✅ Loaded {self.model_data['model_name']} model")
        else:
            print("⚠️ Could not load model. Using fallback predictions.")
            self.model = None
        
        # For real-time data
        self.aqi_service = None
        try:
            self.aqi_service = AQIService()
        except:
            pass
    
    def _load_model(self) -> Optional[Dict]:
        """Load the trained model"""
        try:
            if not os.path.exists(self.model_path):
                print(f"❌ Model file not found: {self.model_path}")
                return None
            
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            return model_data
            
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return None
    
    def prepare_features_for_prediction(self, 
                                      current_data: Dict, 
                                      historical_readings: List[Dict] = None,
                                      prediction_date: datetime = None) -> pd.DataFrame:
        """
        Prepare features for prediction WITHOUT DATA LEAKAGE
        Only uses data available at prediction time
        """
        if prediction_date is None:
            prediction_date = datetime.now()
        
        features = {}
        
        # 1. Basic pollutant data (from current reading)
        pollutant_mapping = {
            'pm25': 'PM2.5',
            'pm10': 'PM10', 
            'o3': 'O3',
            'no2': 'NO2',
            'so2': 'SO2',
            'co': 'CO'
        }
        
        for api_key, feature_key in pollutant_mapping.items():
            if api_key in current_data:
                features[feature_key] = current_data[api_key]
            elif feature_key.lower() in current_data:
                features[feature_key] = current_data[feature_key.lower()]
        
        # 2. Time features (safe - no leakage)
        features['year'] = prediction_date.year
        features['month'] = prediction_date.month
        features['day'] = prediction_date.day
        features['day_of_week'] = prediction_date.weekday()
        features['day_of_year'] = prediction_date.timetuple().tm_yday
        
        # Cyclical encoding
        features['month_sin'] = np.sin(2 * np.pi * features['month'] / 12)
        features['month_cos'] = np.cos(2 * np.pi * features['month'] / 12)
        features['day_sin'] = np.sin(2 * np.pi * features['day_of_week'] / 7)
        features['day_cos'] = np.cos(2 * np.pi * features['day_of_week'] / 7)
        
        # 3. City encoding (safe)
        if self.city_name:
            city_features = [f for f in self.feature_names if f.startswith('city_')]
            for city_feature in city_features:
                city_name_in_feature = city_feature.replace('city_', '').replace('_', ' ')
                features[city_feature] = 1 if self.city_name.lower() == city_name_in_feature.lower() else 0
        
        # 4. Lag features from historical data (SAFE - only past data)
        if historical_readings and len(historical_readings) > 0:
            # Sort by date (ascending)
            historical_readings = sorted(historical_readings, key=lambda x: x.get('date', datetime.min))
            
            # Get AQI values from historical data
            aqi_history = [r.get('aqi') for r in historical_readings if r.get('aqi') is not None]
            
            # Create lag features (only using past data)
            if len(aqi_history) >= 1:
                features['AQI_lag_1d'] = aqi_history[-1] if len(aqi_history) >= 1 else 0
            if len(aqi_history) >= 2:
                features['AQI_lag_2d'] = aqi_history[-2] if len(aqi_history) >= 2 else 0
            if len(aqi_history) >= 3:
                features['AQI_lag_3d'] = aqi_history[-3] if len(aqi_history) >= 3 else 0
            if len(aqi_history) >= 7:
                features['AQI_lag_7d'] = aqi_history[-7] if len(aqi_history) >= 7 else 0
            
            # Create AQI change (safe)
            if len(aqi_history) >= 2:
                features['AQI_change_1d'] = aqi_history[-1] - aqi_history[-2] if len(aqi_history) >= 2 else 0
            
            # Create rolling means (safe - only past data)
            if len(aqi_history) >= 3:
                features['AQI_rolling_mean_3d'] = np.mean(aqi_history[-3:]) if len(aqi_history) >= 3 else 0
            if len(aqi_history) >= 7:
                features['AQI_rolling_mean_7d'] = np.mean(aqi_history[-7:]) if len(aqi_history) >= 7 else 0
        
        # 5. Pollutant interactions (safe - current data only)
        if 'PM2.5' in features and 'PM10' in features:
            if features['PM10'] != 0:
                features['PM25_PM10_ratio'] = features['PM2.5'] / features['PM10']
            features['PM25_PM10_diff'] = features['PM2.5'] - features['PM10']
        
        # 6. Add default values for missing features
        for feature in self.feature_names:
            if feature not in features:
                # Set reasonable defaults
                if 'lag' in feature or 'rolling' in feature:
                    features[feature] = 0  # No historical data
                elif 'city_' in feature:
                    features[feature] = 0  # Not this city
                else:
                    features[feature] = 0
        
        # Create DataFrame
        features_df = pd.DataFrame([features])
        
        # Ensure correct column order
        missing_features = set(self.feature_names) - set(features_df.columns)
        extra_features = set(features_df.columns) - set(self.feature_names)
        
        if missing_features:
            for feature in missing_features:
                features_df[feature] = 0
        
        if extra_features:
            features_df = features_df.drop(columns=list(extra_features))
        
        # Reorder to match training
        features_df = features_df[self.feature_names]
        
        return features_df
    
    def predict_aqi(self, 
                   current_data: Dict = None, 
                   historical_data: List[Dict] = None,
                   days_ahead: int = 1) -> Dict:
        """
        Predict AQI for future days
        Args:
            current_data: Current pollution/weather data
            historical_data: Past AQI readings (max 30 days)
            days_ahead: How many days to predict (1-7)
        Returns:
            Dictionary with predictions
        """
        if self.model is None:
            return self._get_fallback_predictions(days_ahead)
        
        try:
            predictions = []
            
            # If no current data, try to fetch from API
            if current_data is None and self.aqi_service and self.city_name:
                print(f"📡 Fetching current data for {self.city_name}...")
                current_data = self.aqi_service.get_current_aqi(self.city_name)
            
            # Use current time as base
            base_date = datetime.now()
            
            for day_offset in range(1, days_ahead + 1):
                prediction_date = base_date + timedelta(days=day_offset)
                
                # Prepare features for this specific date
                features_df = self.prepare_features_for_prediction(
                    current_data=current_data or {},
                    historical_readings=historical_data or [],
                    prediction_date=prediction_date
                )
                
                # Scale features
                if features_df is not None and not features_df.empty:
                    features_scaled = self.scaler.transform(features_df)
                    
                    # Make prediction
                    predicted_aqi = float(self.model.predict(features_scaled)[0])
                    
                    # Ensure reasonable bounds
                    predicted_aqi = max(0, min(500, predicted_aqi))
                    
                    # Calculate confidence (higher for nearer predictions)
                    confidence = max(0.5, 1.0 - (day_offset * 0.1))
                    
                    # Get AQI category
                    category = self._get_aqi_category(predicted_aqi)
                    
                    predictions.append({
                        'day': day_offset,
                        'date': prediction_date.strftime('%Y-%m-%d'),
                        'predicted_aqi': round(predicted_aqi, 1),
                        'confidence': round(confidence, 2),
                        'category': category,
                        'features_used': len(features_df.columns)
                    })
                else:
                    # Fallback prediction
                    predictions.append(self._create_fallback_prediction(day_offset))
            
            return {
                'success': True,
                'city': self.city_name,
                'model_used': self.model_data['model_name'] if self.model_data else 'fallback',
                'predictions': predictions,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Prediction error: {e}")
            return self._get_fallback_predictions(days_ahead)
    
    def _get_aqi_category(self, aqi: float) -> str:
        """Convert AQI value to category"""
        if aqi <= 50:
            return 'Good'
        elif aqi <= 100:
            return 'Moderate'
        elif aqi <= 150:
            return 'Unhealthy for Sensitive Groups'
        elif aqi <= 200:
            return 'Unhealthy'
        elif aqi <= 300:
            return 'Very Unhealthy'
        else:
            return 'Hazardous'
    
    def _get_fallback_predictions(self, days_ahead: int) -> Dict:
        """Generate fallback predictions when model fails"""
        predictions = []
        
        for day in range(1, days_ahead + 1):
            predictions.append(self._create_fallback_prediction(day))
        
        return {
            'success': False,
            'city': self.city_name,
            'model_used': 'fallback',
            'predictions': predictions,
            'timestamp': datetime.now().isoformat(),
            'note': 'Using fallback predictions due to model error'
        }
    
    def _create_fallback_prediction(self, day_offset: int) -> Dict:
        """Create a simple fallback prediction"""
        prediction_date = datetime.now() + timedelta(days=day_offset)
        
        # Simple prediction: base AQI with some variation
        base_aqi = 150  # Moderate as baseline
        variation = np.random.uniform(-30, 30)
        predicted_aqi = max(0, min(500, base_aqi + variation))
        
        return {
            'day': day_offset,
            'date': prediction_date.strftime('%Y-%m-%d'),
            'predicted_aqi': round(predicted_aqi, 1),
            'confidence': round(max(0.5, 1.0 - (day_offset * 0.2)), 2),
            'category': self._get_aqi_category(predicted_aqi),
            'note': 'Fallback prediction'
        }
    
    def test_prediction(self):
        """Test the predictor with sample data"""
        print("\n🧪 Testing Predictor...")
        
        # Create sample current data (similar to OpenWeather API response)
        sample_current_data = {
            'pm25': 45.5,
            'pm10': 78.2,
            'no2': 25.1,
            'so2': 8.3,
            'co': 450.2,
            'o3': 32.7,
            'temperature': 28.5,
            'humidity': 65,
            'wind_speed': 12.3
        }
        
        # Create sample historical data (last 7 days)
        sample_history = []
        base_date = datetime.now() - timedelta(days=7)
        
        for i in range(7):
            date = base_date + timedelta(days=i)
            sample_history.append({
                'date': date,
                'aqi': np.random.uniform(100, 200),
                'pm25': np.random.uniform(30, 60)
            })
        
        # Make predictions
        result = self.predict_aqi(
            current_data=sample_current_data,
            historical_data=sample_history,
            days_ahead=3
        )
        
        print(f"✅ Test predictions for {result['city'] or 'test city'}:")
        print(f"   Model used: {result['model_used']}")
        print(f"   Success: {result['success']}")
        
        for pred in result['predictions']:
            print(f"\n   Day {pred['day']} ({pred['date']}):")
            print(f"     Predicted AQI: {pred['predicted_aqi']} ({pred['category']})")
            print(f"     Confidence: {pred['confidence']*100:.0f}%")
            if 'note' in pred:
                print(f"     Note: {pred['note']}")
        
        return result

# Flask API Integration Helper
class PredictorAPI:
    """Helper class for Flask API integration"""
    
    @staticmethod
    def get_predictions_for_city(city_name: str, days: int = 3):
        """Get predictions for a city via Flask API"""
        try:
            # Initialize predictor
            predictor = AQIPredictor(city_name=city_name)
            
            # In real scenario, fetch historical data from database
            historical_data = []
            
            # Make predictions
            result = predictor.predict_aqi(
                current_data=None,  # Will be fetched by predictor
                historical_data=historical_data,
                days_ahead=days
            )
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'city': city_name,
                'predictions': []
            }
    
    @staticmethod
    def format_predictions_for_frontend(predictions_data: Dict) -> Dict:
        """Format predictions for frontend display"""
        if not predictions_data.get('success', False):
            return {
                'success': False,
                'message': 'Could not generate predictions',
                'predictions': []
            }
        
        formatted = {
            'success': True,
            'city': predictions_data.get('city', 'Unknown'),
            'model': predictions_data.get('model_used', 'xgboost'),
            'predictions': [],
            'timestamp': predictions_data.get('timestamp', datetime.now().isoformat())
        }
        
        for pred in predictions_data.get('predictions', []):
            formatted['predictions'].append({
                'day': f"Day {pred['day']}",
                'date': pred['date'],
                'predicted_aqi': pred['predicted_aqi'],
                'confidence': pred['confidence'],
                'category': pred['category'],
                'color': PredictorAPI._get_aqi_color(pred['predicted_aqi'])
            })
        
        return formatted
    
    @staticmethod
    def _get_aqi_color(aqi: float) -> str:
        """Get color for AQI value"""
        if aqi <= 50:
            return '#00E400'  # Green
        elif aqi <= 100:
            return '#FFFF00'  # Yellow
        elif aqi <= 150:
            return '#FF7E00'  # Orange
        elif aqi <= 200:
            return '#FF0000'  # Red
        elif aqi <= 300:
            return '#99004C'  # Purple
        else:
            return '#7E0023'  # Maroon

# Quick test function
def test_predictor():
    """Test the predictor"""
    print("="*60)
    print("🧪 TESTING AQI PREDICTOR")
    print("="*60)
    
    # Test with Delhi
    predictor = AQIPredictor(city_name="Delhi")
    
    # Run test prediction
    result = predictor.test_prediction()
    
    print("\n" + "="*60)
    print("✅ PREDICTOR TEST COMPLETE")
    print("="*60)
    
    return result

if __name__ == "__main__":
    test_predictor()