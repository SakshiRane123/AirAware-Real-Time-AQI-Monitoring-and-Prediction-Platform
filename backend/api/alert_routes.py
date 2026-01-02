# backend/api/alert_routes.py
from flask import Blueprint, request, jsonify
from services.email_service import EmailService
from datetime import datetime  # ✅ ADD THIS IMPORT
from database.db_connection import get_db
import re

alert_bp = Blueprint('alert', __name__, url_prefix='/api/alerts')
email_service = EmailService()

@alert_bp.route('/subscribe', methods=['POST'])
def subscribe_alerts():
    """Subscribe to AQI alerts"""
    try:
        data = request.json
        email = data.get('email')
        city = data.get('city')
        threshold = data.get('threshold', 150)
        
        if not email or not city:
            return jsonify({'error': 'Email and city are required'}), 400
        
        # Validate email format
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        print(f"📧 Subscription attempt: {email} for {city} (threshold: {threshold})")
        
        # Send welcome email
        success = email_service.send_welcome_email(email, city)
        
        if success:
            print(f"✅ Welcome email sent to {email}")
            return jsonify({
                'success': True,
                'message': f'Successfully subscribed to alerts for {city}!',
                'email': email,
                'city': city,
                'threshold': threshold,
                'timestamp': datetime.now().isoformat()
            })
        else:
            print(f"❌ Failed to send welcome email to {email}")
            return jsonify({
                'success': False,
                'error': 'Failed to send welcome email. Check email configuration.'
            })
            
    except Exception as e:
        print(f"❌ Subscription error: {e}")
        return jsonify({'error': str(e)}), 500

@alert_bp.route('/unsubscribe', methods=['POST'])
def unsubscribe_alerts():
    """Unsubscribe from AQI alerts"""
    try:
        data = request.json
        email = data.get('email')
        city = data.get('city')
        
        if not email or not city:
            return jsonify({'error': 'Email and city are required'}), 400
        
        print(f"📧 Unsubscribe: {email} from {city}")
        
        return jsonify({
            'success': True,
            'message': f'Successfully unsubscribed from {city} alerts',
            'email': email,
            'city': city
        })
        
    except Exception as e:
        print(f"❌ Unsubscribe error: {e}")
        return jsonify({'error': str(e)}), 500

@alert_bp.route('/send-test', methods=['POST'])
def send_test_alert():
    """Send a test alert email"""
    try:
        data = request.json
        email = data.get('email')
        city = data.get('city')
        current_aqi = data.get('current_aqi', 200)
        threshold = data.get('threshold', 150)
        
        if not email or not city:
            return jsonify({'error': 'Email and city are required'}), 400
        
        print(f"📧 Test email request: {email} for {city}")
        
        # Send test alert email
        success = email_service.send_aqi_alert(
            to_email=email,
            city_name=city,
            current_aqi=current_aqi,
            threshold_aqi=threshold
        )
        
        if success:
            print(f"✅ Test email sent to {email}")
            return jsonify({
                'success': True,
                'message': f'Test alert email sent to {email}!'
            })
        else:
            print(f"❌ Failed to send test email to {email}")
            return jsonify({
                'success': False,
                'error': 'Failed to send test email. Check email configuration.'
            })
            
    except Exception as e:
        print(f"❌ Test email error: {e}")
        return jsonify({'error': str(e)}), 500