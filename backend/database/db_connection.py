# backend/database/db_connection.py
import mysql.connector
from mysql.connector import pooling
import os
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'aqi_database'),
    'port': os.getenv('DB_PORT', 3306),
    'charset': 'utf8mb4',
    'use_unicode': True,
    'autocommit': True
}

# Create connection pool
connection_pool = None

def init_connection_pool():
    """Initialize connection pool"""
    global connection_pool
    try:
        connection_pool = mysql.connector.pooling.MySQLConnectionPool(
            pool_name="aqi_pool",
            pool_size=5,
            **DB_CONFIG
        )
        print(f"✅ Database connection pool created for {DB_CONFIG['database']}")
        return True
    except mysql.connector.Error as err:
        print(f"❌ Database connection error: {err}")
        return False

def get_db_connection():
    """Get a database connection from pool"""
    global connection_pool
    
    # Initialize pool if not exists
    if connection_pool is None:
        if not init_connection_pool():
            return None
    
    try:
        connection = connection_pool.get_connection()
        return connection
    except mysql.connector.Error as err:
        print(f"❌ Failed to get database connection: {err}")
        return None

def get_db():
    """Alias for get_db_connection for compatibility"""
    return get_db_connection()

def close_all_connections():
    """Close all connections in pool"""
    global connection_pool
    if connection_pool:
        connection_pool.close_all()
        print("✅ All database connections closed")

def test_connection():
    """Test database connection"""
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            print("✅ Database connection test successful")
            return True
        return False
    except Exception as e:
        print(f"❌ Database connection test failed: {e}")
        return False

# Initialize on import
init_connection_pool()