import os
import psycopg2
from dotenv import load_dotenv

# Tải các biến môi trường từ file .env
load_dotenv()

def get_db_connection():
    """
    Tạo và trả về một kết nối đến database PostgreSQL.
    """
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            dbname=os.getenv("DB_NAME"),
            sslmode=os.getenv("DB_SSL_MODE", "prefer") # Mặc định là 'prefer' nếu không có
        )
        print("LOG: Kết nối đến database PostgreSQL thành công!")
        return conn
    except Exception as e:
        print(f"LỖI: Không thể kết nối đến database PostgreSQL: {e}")
        return None