import sqlite3
import datetime
import logging

DB_PATH = "smart_photo_organizer.db"
logger = logging.getLogger(__name__)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS file_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_path TEXT,
            new_path TEXT,
            category TEXT,
            timestamp DATETIME,
            status TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_operation(original_path, new_path, category, status="moved"):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO file_log (original_path, new_path, category, timestamp, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (original_path, new_path, category, datetime.datetime.now(), status))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Database error: {e}")
