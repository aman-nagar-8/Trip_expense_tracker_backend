import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "trip_expense_tracker"),
}

def connect_to_mysql():
    """Verify the XAMPP MariaDB/MySQL connection and create project tables."""
    connection = mysql.connector.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(120) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trips (
            id INT AUTO_INCREMENT PRIMARY KEY,
            start_date DATE NULL,
            cover TEXT NULL,
            created_by_user_id VARCHAR(100) NULL,
            created_by_email VARCHAR(255) NULL,
            created_at DATETIME NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trip_members (
            id INT AUTO_INCREMENT PRIMARY KEY,
            trip_id INT NOT NULL,
            member_email VARCHAR(255) NOT NULL,
            CONSTRAINT fk_trip_members_trip
                FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE,
            UNIQUE KEY unique_trip_member (trip_id, member_email)
        )
    """)
    connection.commit()
    cursor.close()
    connection.close()
    print("Connected to MySQL/MariaDB; tables are ready.")

def close_mysql_connection():
    # Connections are opened per request and closed by get_db().
    print("MySQL request connections are closed individually.")

def get_db():
    """FastAPI dependency: provide one database connection per request."""
    connection = mysql.connector.connect(**DB_CONFIG)
    try:
        yield connection
    finally:
        connection.close()
