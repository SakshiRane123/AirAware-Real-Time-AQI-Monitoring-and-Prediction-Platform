# backend/api/auth_routes.py
from flask import Blueprint, request, jsonify
import bcrypt
import jwt
import secrets
from datetime import datetime, timedelta
from database.db_connection import get_db
from config import Config
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
SECRET_KEY = Config.SECRET_KEY
# Password validation regex
PASSWORD_REGEX = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.json
        email = data.get('email', '').strip()
        password = data.get('password', '')
        name = data.get('name', '').strip()
        
        # Validation
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Email validation
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Password strength validation
        if len(password) < 8:
            return jsonify({'error': 'Password must be at least 8 characters long'}), 400
        
        # Check if user exists
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            cursor.close()
            return jsonify({'error': 'User already exists'}), 400
        
        # Hash password
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
        
        # Generate verification token
        verification_token = secrets.token_urlsafe(32)
        
        # Insert user
        cursor.execute("""
            INSERT INTO users (email, password_hash, name, verification_token)
            VALUES (%s, %s, %s, %s)
        """, (email, password_hash.decode('utf-8'), name, verification_token))
        
        user_id = cursor.lastrowid
        db.commit()
        
        # Generate JWT token
        token_payload = {
            'user_id': user_id,
            'email': email,
            'exp': datetime.utcnow() + timedelta(days=7)
        }
        token = jwt.encode(token_payload, SECRET_KEY, algorithm='HS256')
        
        cursor.close()
        
        return jsonify({
            'success': True,
            'message': 'User registered successfully',
            'token': token,
            'user': {
                'id': user_id,
                'email': email,
                'name': name
            }
        }), 201
        
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({'error': 'Registration failed. Please try again.'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login existing user"""
    try:
        data = request.json
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        # Get user
        cursor.execute("""
            SELECT id, email, password_hash, name, is_verified 
            FROM users WHERE email = %s
        """, (email,))
        
        user = cursor.fetchone()
        
        if not user:
            cursor.close()
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            cursor.close()
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Check if verified (optional for now)
        if not user['is_verified']:
            # For now, we'll allow login but can restrict later
            pass
        
        # Generate JWT token
        token_payload = {
            'user_id': user['id'],
            'email': user['email'],
            'exp': datetime.utcnow() + timedelta(days=7)
        }
        token = jwt.encode(token_payload, SECRET_KEY, algorithm='HS256')
        
        # Store session (optional)
        cursor.execute("""
            INSERT INTO user_sessions (user_id, session_token, expires_at)
            VALUES (%s, %s, %s)
        """, (user['id'], token, datetime.utcnow() + timedelta(days=7)))
        
        db.commit()
        cursor.close()
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user['id'],
                'email': user['email'],
                'name': user['name']
            }
        })
        
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'error': 'Login failed. Please try again.'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout user"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'No token provided'}), 401
        
        token = auth_header.split(' ')[1] if ' ' in auth_header else auth_header
        
        # Remove session from database
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM user_sessions WHERE session_token = %s", (token,))
        db.commit()
        cursor.close()
        
        return jsonify({'success': True, 'message': 'Logged out successfully'})
        
    except Exception as e:
        print(f"Logout error: {e}")
        return jsonify({'error': 'Logout failed'}), 500

@auth_bp.route('/verify', methods=['GET'])
def verify_token():
    """Verify JWT token"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'No token provided'}), 401
        
        token = auth_header.split(' ')[1] if ' ' in auth_header else auth_header
        
        # Decode token
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        
        # Check if token exists in database (optional)
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT u.id, u.email, u.name 
            FROM users u
            JOIN user_sessions s ON u.id = s.user_id
            WHERE s.session_token = %s AND s.expires_at > NOW()
        """, (token,))
        
        session = cursor.fetchone()
        cursor.close()
        
        if not session:
            return jsonify({'valid': False, 'error': 'Session expired or invalid'})
        
        return jsonify({
            'valid': True,
            'user': {
                'id': session['id'],
                'email': session['email'],
                'name': session['name']
            }
        })
        
    except jwt.ExpiredSignatureError:
        return jsonify({'valid': False, 'error': 'Token expired'})
    except jwt.InvalidTokenError:
        return jsonify({'valid': False, 'error': 'Invalid token'})
    except Exception as e:
        print(f"Token verification error: {e}")
        return jsonify({'valid': False, 'error': 'Token verification failed'})

@auth_bp.route('/profile', methods=['GET'])
def get_profile():
    """Get user profile"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'No token provided'}), 401
        
        token = auth_header.split(' ')[1] if ' ' in auth_header else auth_header
        
        # Verify token and get user
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        user_id = payload['user_id']
        
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, email, name, phone, city_preference, alert_threshold, created_at
            FROM users WHERE id = %s
        """, (user_id,))
        
        user = cursor.fetchone()
        cursor.close()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'success': True,
            'user': user
        })
        
    except Exception as e:
        print(f"Profile error: {e}")
        return jsonify({'error': 'Failed to fetch profile'}), 500

@auth_bp.route('/profile', methods=['PUT'])
def update_profile():
    """Update user profile"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'No token provided'}), 401
        
        token = auth_header.split(' ')[1] if ' ' in auth_header else auth_header
        
        # Verify token and get user
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        user_id = payload['user_id']
        
        data = request.json
        name = data.get('name')
        phone = data.get('phone')
        city_preference = data.get('city_preference')
        alert_threshold = data.get('alert_threshold')
        
        db = get_db()
        cursor = db.cursor()
        
        # Build update query
        updates = []
        values = []
        
        if name is not None:
            updates.append("name = %s")
            values.append(name)
        
        if phone is not None:
            updates.append("phone = %s")
            values.append(phone)
        
        if city_preference is not None:
            updates.append("city_preference = %s")
            values.append(city_preference)
        
        if alert_threshold is not None:
            updates.append("alert_threshold = %s")
            values.append(alert_threshold)
        
        if updates:
            values.append(user_id)
            query = f"UPDATE users SET {', '.join(updates)} WHERE id = %s"
            cursor.execute(query, tuple(values))
            db.commit()
        
        cursor.close()
        
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully'
        })
        
    except Exception as e:
        print(f"Profile update error: {e}")
        return jsonify({'error': 'Failed to update profile'}), 500