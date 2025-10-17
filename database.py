import sqlite3
import logging
from datetime import datetime
from typing import List, Dict, Optional
import json

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_name: str = 'chatbot.db'):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Create a database connection"""
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Initialize database tables"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Table for users
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    phone_number TEXT UNIQUE NOT NULL,
                    first_contact TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_contact TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    message_count INTEGER DEFAULT 0
                )
            ''')
            
            # Table for messages
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    phone_number TEXT NOT NULL,
                    direction TEXT NOT NULL,
                    message_body TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    message_sid TEXT,
                    status TEXT,
                    FOREIGN KEY (phone_number) REFERENCES users(phone_number)
                )
            ''')
            
            # Table for message status updates
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS message_status (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message_sid TEXT NOT NULL,
                    status TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    error_code TEXT,
                    error_message TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing database: {str(e)}")
            raise
    
    def save_user(self, phone_number: str):
        """Save or update user information"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users (phone_number, first_contact, last_contact, message_count)
                VALUES (?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, 1)
                ON CONFLICT(phone_number) 
                DO UPDATE SET 
                    last_contact = CURRENT_TIMESTAMP,
                    message_count = message_count + 1
            ''', (phone_number,))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error saving user: {str(e)}")
            raise
    
    def save_message(self, phone_number: str, direction: str, message_body: str, 
                     message_sid: Optional[str] = None, status: Optional[str] = None):
        """Save a message to the database"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO messages (phone_number, direction, message_body, message_sid, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (phone_number, direction, message_body, message_sid, status))
            
            conn.commit()
            conn.close()
            logger.info(f"Message saved: {direction} - {phone_number}")
        except Exception as e:
            logger.error(f"Error saving message: {str(e)}")
            raise
    
    def save_message_status(self, message_sid: str, status: str, 
                           error_code: Optional[str] = None, 
                           error_message: Optional[str] = None):
        """Save message status update"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO message_status (message_sid, status, error_code, error_message)
                VALUES (?, ?, ?, ?)
            ''', (message_sid, status, error_code, error_message))
            
            conn.commit()
            conn.close()
            logger.info(f"Message status saved: {message_sid} - {status}")
        except Exception as e:
            logger.error(f"Error saving message status: {str(e)}")
            raise
    
    def get_conversation_history(self, phone_number: str, limit: int = 50) -> List[Dict]:
        """Get conversation history for a phone number"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT direction, message_body, timestamp, status
                FROM messages
                WHERE phone_number = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (phone_number, limit))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [
                {
                    'direction': row[0],
                    'message': row[1],
                    'timestamp': row[2],
                    'status': row[3]
                }
                for row in rows
            ]
        except Exception as e:
            logger.error(f"Error getting conversation history: {str(e)}")
            return []
    
    def get_user_stats(self) -> Dict:
        """Get overall statistics"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Total users
            cursor.execute('SELECT COUNT(*) FROM users')
            total_users = cursor.fetchone()[0]
            
            # Total messages
            cursor.execute('SELECT COUNT(*) FROM messages')
            total_messages = cursor.fetchone()[0]
            
            # Messages today
            cursor.execute('''
                SELECT COUNT(*) FROM messages 
                WHERE DATE(timestamp) = DATE('now')
            ''')
            messages_today = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_users': total_users,
                'total_messages': total_messages,
                'messages_today': messages_today
            }
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return {}
