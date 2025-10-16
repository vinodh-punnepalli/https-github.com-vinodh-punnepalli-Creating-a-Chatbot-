import sqlite3
import json
from threading import Lock
import logging

# Set up logger
logger = logging.getLogger(__name__)

class FeedbackModule:
    _instance = None
    _lock = Lock()
    
    def __new__(cls, db_path="chatbot_feedback.db"):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(FeedbackModule, cls).__new__(cls)
                    cls._instance._initialize(db_path)
        return cls._instance
    
    def _initialize(self, db_path):
        self.db_path = db_path
        self._create_tables()
        logger.info(f"Initialized FeedbackModule with database at {db_path}")
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT,
                user_rating INTEGER,
                user_comment TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """)
            
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversation_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT,
                user_input TEXT,
                bot_response TEXT,
                metadata TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """)
            conn.commit()
    
    def _get_connection(self):
        """Create a new connection for each thread"""
        return sqlite3.connect(self.db_path, check_same_thread=False)
    
    def log_conversation(self, conversation_id: str, user_input: str, bot_response: str, metadata: dict):
        """Log conversation details"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO conversation_logs (conversation_id, user_input, bot_response, metadata)
            VALUES (?, ?, ?, ?)
            """, (conversation_id, user_input, bot_response, json.dumps(metadata)))
            conn.commit()
    
    def record_feedback(self, conversation_id: str, rating: int, comment: str = ""):
        """Record user feedback"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO feedback (conversation_id, user_rating, user_comment)
            VALUES (?, ?, ?)
            """, (conversation_id, rating, comment))
            conn.commit()