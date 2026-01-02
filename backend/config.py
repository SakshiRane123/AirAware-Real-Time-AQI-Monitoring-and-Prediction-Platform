# backend/config.py - UPDATED
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    
    # Database configuration
    if os.getenv('USE_SQLITE', 'False') == 'True':
        SQLALCHEMY_DATABASE_URI = 'sqlite:///aqi.db'
        print("Using SQLite database...")
    else:
        # MySQL configuration
        DB_HOST = os.getenv('DB_HOST', 'localhost')
        DB_USER = os.getenv('DB_USER', 'root')
        DB_PASSWORD = os.getenv('DB_PASSWORD', '')
        DB_NAME = os.getenv('DB_NAME', 'aqi_database')
        
        SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}'
        print("Using MySQL database...")
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # API Keys
    OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY')
    WAQI_API_KEY = os.getenv('WAQI_API_KEY')
    
    # Email configuration
    EMAIL_HOST = os.getenv('EMAIL_HOST')
    EMAIL_PORT = os.getenv('EMAIL_PORT')
    EMAIL_USER = os.getenv('EMAIL_USER')
    EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD')

# ✅ Make SECRET_KEY directly accessible if needed
SECRET_KEY = Config.SECRET_KEY