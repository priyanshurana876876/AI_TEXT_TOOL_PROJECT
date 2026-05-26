import os
import pymysql
import pymysql.cursors
from dotenv import load_dotenv

load_dotenv()

DB_NAME = os.getenv("DB_NAME", "ai_text_tool")

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "200317",
    "database": DB_NAME,
    "cursorclass": pymysql.cursors.DictCursor
}


def get_db():
    try:
        return pymysql.connect(**DB_CONFIG)
    except Exception as e:
        print("[DB ERROR]", e)
        return None


def init_db():
    try:
        conn = pymysql.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            cursorclass=pymysql.cursors.DictCursor
        )

        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                tool_name VARCHAR(100) NOT NULL,
                input_text LONGTEXT NOT NULL,
                output_text LONGTEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        conn.commit()
        cursor.close()
        conn.close()
        print("[DB] Database initialized successfully.")

    except Exception as e:
        print("[DB INIT ERROR]", e)


def save_history(user_id, tool_name, input_text, output_text):
    conn = get_db()

    if conn is None:
        return

    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO history (user_id, tool_name, input_text, output_text)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, tool_name, input_text, output_text)
        )
        conn.commit()
    except Exception as e:
        print("[HISTORY ERROR]", e)
    finally:
        cursor.close()
        conn.close()