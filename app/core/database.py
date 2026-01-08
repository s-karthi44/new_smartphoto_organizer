import sqlite3
import datetime
import logging
import json

DB_PATH = "smart_photo_organizer.db"
logger = logging.getLogger(__name__)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Check if we need to migrate (simple hack: try add column, ignore error)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS file_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_path TEXT,
            new_path TEXT,
            category TEXT,
            timestamp DATETIME,
            status TEXT,
            ocr_text TEXT,
            embedding BLOB
        )
    ''')
    
    # Auto-migration for existing users (try to add columns if missing)
    try:
        cursor.execute("ALTER TABLE file_log ADD COLUMN ocr_text TEXT")
    except:
        pass
    try:
        cursor.execute("ALTER TABLE file_log ADD COLUMN embedding BLOB")
    except:
        pass
        
    conn.commit()
    conn.close()

def log_operation(original_path, new_path, category, status="moved", ocr_text="", embedding=None):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Serialize embedding if present
        emb_blob = None
        if embedding is not None:
             # Assuming embedding is a list or numpy array, pickle or simple json dump to bytes
             # JSON is safer for portable reading, but BLOB usually implies bytes. 
             # Let's use JSON string encoded to bytes for simplicity.
             emb_blob = json.dumps(embedding).encode('utf-8')

        cursor.execute('''
            INSERT INTO file_log (original_path, new_path, category, timestamp, status, ocr_text, embedding)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (original_path, new_path, category, datetime.datetime.now(), status, ocr_text, emb_blob))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Database error: {e}")

def get_all_embeddings():
    """Retrieve all embeddings for search."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, original_path, category, embedding, ocr_text FROM file_log WHERE embedding IS NOT NULL")
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for r in rows:
            try:
                emb = json.loads(r[3].decode('utf-8'))
                results.append({
                    "id": r[0],
                    "path": r[1],
                    "category": r[2],
                    "embedding": emb,
                    "ocr_text": r[4]
                })
            except:
                continue
        return results
    except Exception as e:
        logger.error(f"DB Retrieval error: {e}")
        return []

def get_recent_logs(limit=50):
    """Retrieve recent operations for the gallery."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT original_path, new_path, category, status, timestamp FROM file_log ORDER BY id DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for r in rows:
            results.append({
                "original_path": r[0],
                "new_path": r[1],
                "category": r[2],
                "status": r[3],
                "timestamp": r[4]
            })
        return results
    except Exception as e:
        logger.error(f"DB Log Retrieval error: {e}")
        return []
