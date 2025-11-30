import sqlite3
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from config.config import DATABASE_PATH, DATABASE_URL

def get_db_connection():
    """Get a direct SQLite connection"""
    return sqlite3.connect(str(DATABASE_PATH))

def get_sqlalchemy_engine():
    """Get SQLAlchemy engine for LangChain tools"""
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    return engine

def test_connection():
    """Test database connection"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM customers")
        count = cursor.fetchone()[0]
        conn.close()
        print(f"Database connection successful. Found {count} customers.")
        return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False

def get_customer_by_email(email):
    """Get customer information by email"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.*, sp.name as plan_name, sp.monthly_cost
        FROM customers c
        LEFT JOIN service_plans sp ON c.service_plan_id = sp.plan_id
        WHERE c.email = ?
    """, (email,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        columns = [description[0] for description in cursor.description]
        return dict(zip(columns, result))
    return None
