# backend/services/health_advisory.py

class HealthAdvisory:
    def get_recommendations(self, aqi_value):
        """Get health recommendations based on AQI"""
        aqi = int(aqi_value)
        
        if aqi <= 50:
            return self._good_air_quality()
        elif aqi <= 100:
            return self._moderate_air_quality()
        elif aqi <= 150:
            return self._unhealthy_sensitive()
        elif aqi <= 200:
            return self._unhealthy()
        elif aqi <= 300:
            return self._very_unhealthy()
        else:
            return self._hazardous()
    
    def _good_air_quality(self):
        return {
            'general': 'Air quality is satisfactory. Enjoy outdoor activities.',
            'children': 'Safe for all outdoor activities.',
            'elderly': 'Safe for normal activities.',
            'asthma_patients': 'Low risk. Carry inhaler as precaution.',
            'precautions': ['None needed'],
            'mask_recommended': False
        }
    
    def _moderate_air_quality(self):
        return {
            'general': 'Acceptable air quality. Sensitive individuals may experience discomfort.',
            'children': 'Limit prolonged outdoor exertion.',
            'elderly': 'Take it easy during outdoor activities.',
            'asthma_patients': 'Consider reducing intense outdoor activities.',
            'precautions': ['Stay hydrated', 'Take breaks if exercising outdoors'],
            'mask_recommended': False
        }
    
    def _unhealthy_sensitive(self):
        return {
            'general': 'Members of sensitive groups may experience health effects.',
            'children': 'Avoid prolonged outdoor activities.',
            'elderly': 'Avoid strenuous activities outdoors.',
            'asthma_patients': 'Avoid outdoor activities. Use inhaler as prescribed.',
            'precautions': ['Close windows', 'Use air purifiers', 'Avoid busy roads'],
            'mask_recommended': True
        }
    
    def _unhealthy(self):
        return {
            'general': 'Everyone may begin to experience health effects.',
            'children': 'Avoid all outdoor activities.',
            'elderly': 'Stay indoors as much as possible.',
            'asthma_patients': 'Stay indoors. Keep medications handy.',
            'precautions': ['Stay indoors', 'Use N95 masks if going out', 'Run air purifiers'],
            'mask_recommended': True
        }
    
    def _very_unhealthy(self):
        return {
            'general': 'Health alert: everyone may experience more serious health effects.',
            'children': 'Must stay indoors.',
            'elderly': 'Stay indoors with windows closed.',
            'asthma_patients': 'High risk. Stay indoors with air purifier.',
            'precautions': ['Avoid all outdoor activities', 'Use air purifiers', 'Wear N95 masks'],
            'mask_recommended': True
        }
    
    def _hazardous(self):
        return {
            'general': 'Emergency conditions. Entire population is likely to be affected.',
            'children': 'Emergency - stay indoors at all times.',
            'elderly': 'Emergency - avoid any exposure to outdoor air.',
            'asthma_patients': 'Emergency - high risk of attacks.',
            'precautions': ['Stay indoors', 'Use air purifiers', 'Wear N95 masks if essential to go out'],
            'mask_recommended': True
        }