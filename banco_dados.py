import sqlite3
import logging
from datetime import datetime
from typing import List, Dict, Optional
import json

logger = logging.getLogger(__name__)

class BancoDados:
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
            
            # Table for clinical sessions
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    phone_number TEXT NOT NULL,
                    patient_id TEXT,
                    state TEXT NOT NULL,
                    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed BOOLEAN DEFAULT 0,
                    FOREIGN KEY (phone_number) REFERENCES users(phone_number)
                )
            ''')
            
            # Table for clinical cases
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS clinical_cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    patient_id TEXT,
                    diagnosis TEXT,
                    disease_id TEXT,
                    primary_disease TEXT,
                    probability REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed BOOLEAN DEFAULT 0,
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                )
            ''')
            
            # Table for disease probabilities (multi-disease support)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS disease_probabilities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id INTEGER NOT NULL,
                    disease_id TEXT NOT NULL,
                    probability REAL NOT NULL,
                    active_rules TEXT,
                    explanation TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (case_id) REFERENCES clinical_cases(id)
                )
            ''')
            
            # Table for collected symptoms
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS symptoms_collected (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id INTEGER NOT NULL,
                    symptom_type TEXT NOT NULL,
                    value TEXT NOT NULL,
                    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (case_id) REFERENCES clinical_cases(id)
                )
            ''')
            
            # Table for collected exams
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS exams_collected (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id INTEGER NOT NULL,
                    exam_type TEXT NOT NULL,
                    result TEXT NOT NULL,
                    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (case_id) REFERENCES clinical_cases(id)
                )
            ''')
            
            # Table for decision log (audit trail)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS decision_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id INTEGER NOT NULL,
                    active_rules TEXT NOT NULL,
                    probability REAL NOT NULL,
                    recommendation TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (case_id) REFERENCES clinical_cases(id)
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
    
    # ==================== MÉTODOS PARA SESSÕES CLÍNICAS ====================
    
    def create_session(self, phone_number: str, patient_id: Optional[str] = None) -> int:
        """Create a new clinical session"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sessions (phone_number, patient_id, state)
                VALUES (?, ?, 'inicio')
            ''', (phone_number, patient_id))
            
            session_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            logger.info(f"Session created: {session_id} for {phone_number}")
            return session_id
        except Exception as e:
            logger.error(f"Error creating session: {str(e)}")
            raise
    
    def get_active_session(self, phone_number: str) -> Optional[Dict]:
        """Get active (incomplete) session for a phone number"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, patient_id, state, started_at, updated_at
                FROM sessions
                WHERE phone_number = ? AND completed = 0
                ORDER BY started_at DESC
                LIMIT 1
            ''', (phone_number,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'id': row[0],
                    'patient_id': row[1],
                    'state': row[2],
                    'started_at': row[3],
                    'updated_at': row[4]
                }
            return None
        except Exception as e:
            logger.error(f"Error getting active session: {str(e)}")
            return None
    
    def update_session_state(self, session_id: int, new_state: str):
        """Update session state"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE sessions 
                SET state = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (new_state, session_id))
            
            conn.commit()
            conn.close()
            logger.info(f"Session {session_id} updated to state: {new_state}")
        except Exception as e:
            logger.error(f"Error updating session state: {str(e)}")
            raise
    
    def complete_session(self, session_id: int):
        """Mark session as completed"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE sessions 
                SET completed = 1, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (session_id,))
            
            conn.commit()
            conn.close()
            logger.info(f"Session {session_id} completed")
        except Exception as e:
            logger.error(f"Error completing session: {str(e)}")
            raise
    
    # ==================== MÉTODOS PARA CASOS CLÍNICOS ====================
    
    def create_clinical_case(self, session_id: int, patient_id: Optional[str] = None) -> int:
        """Create a new clinical case"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO clinical_cases (session_id, patient_id, diagnosis)
                VALUES (?, ?, 'Tuberculose Pulmonar')
            ''', (session_id, patient_id))
            
            case_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            logger.info(f"Clinical case created: {case_id}")
            return case_id
        except Exception as e:
            logger.error(f"Error creating clinical case: {str(e)}")
            raise
    
    def get_case_by_session(self, session_id: int) -> Optional[Dict]:
        """Get clinical case for a session"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, patient_id, diagnosis, probability, created_at, completed
                FROM clinical_cases
                WHERE session_id = ?
                ORDER BY created_at DESC
                LIMIT 1
            ''', (session_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'id': row[0],
                    'patient_id': row[1],
                    'diagnosis': row[2],
                    'probability': row[3],
                    'created_at': row[4],
                    'completed': row[5]
                }
            return None
        except Exception as e:
            logger.error(f"Error getting case: {str(e)}")
            return None
    
    def update_case_probability(self, case_id: int, probability: float):
        """Update case probability"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE clinical_cases 
                SET probability = ?
                WHERE id = ?
            ''', (probability, case_id))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error updating probability: {str(e)}")
            raise
    
    def complete_case(self, case_id: int):
        """Mark case as completed"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE clinical_cases 
                SET completed = 1
                WHERE id = ?
            ''', (case_id,))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error completing case: {str(e)}")
            raise
    
    # ==================== MÉTODOS PARA SINTOMAS ====================
    
    def add_symptom(self, case_id: int, symptom_type: str, value: str):
        """Add a symptom to a case"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO symptoms_collected (case_id, symptom_type, value)
                VALUES (?, ?, ?)
            ''', (case_id, symptom_type, value))
            
            conn.commit()
            conn.close()
            logger.info(f"Symptom added to case {case_id}: {symptom_type}")
        except Exception as e:
            logger.error(f"Error adding symptom: {str(e)}")
            raise
    
    def get_symptoms(self, case_id: int) -> List[Dict]:
        """Get all symptoms for a case"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT symptom_type, value, collected_at
                FROM symptoms_collected
                WHERE case_id = ?
            ''', (case_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [
                {
                    'symptom_type': row[0],
                    'value': row[1],
                    'collected_at': row[2]
                }
                for row in rows
            ]
        except Exception as e:
            logger.error(f"Error getting symptoms: {str(e)}")
            return []
    
    # ==================== MÉTODOS PARA EXAMES ====================
    
    def add_exam(self, case_id: int, exam_type: str, result: str):
        """Add an exam result to a case"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO exams_collected (case_id, exam_type, result)
                VALUES (?, ?, ?)
            ''', (case_id, exam_type, result))
            
            conn.commit()
            conn.close()
            logger.info(f"Exam added to case {case_id}: {exam_type} = {result}")
        except Exception as e:
            logger.error(f"Error adding exam: {str(e)}")
            raise
    
    def get_exams(self, case_id: int) -> List[Dict]:
        """Get all exams for a case"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT exam_type, result, collected_at
                FROM exams_collected
                WHERE case_id = ?
            ''', (case_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [
                {
                    'exam_type': row[0],
                    'result': row[1],
                    'collected_at': row[2]
                }
                for row in rows
            ]
        except Exception as e:
            logger.error(f"Error getting exams: {str(e)}")
            return []
    
    # ==================== LOG DE DECISÕES ====================
    
    def log_decision(self, case_id: int, active_rules: List[str], probability: float, recommendation: Optional[str] = None):
        """Log a diagnostic decision for audit trail"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            rules_json = json.dumps(active_rules)
            
            cursor.execute('''
                INSERT INTO decision_log (case_id, active_rules, probability, recommendation)
                VALUES (?, ?, ?, ?)
            ''', (case_id, rules_json, probability, recommendation))
            
            conn.commit()
            conn.close()
            logger.info(f"Decision logged for case {case_id}: {probability}%")
        except Exception as e:
            logger.error(f"Error logging decision: {str(e)}")
            raise
    
    # ==================== MULTI-DISEASE SUPPORT ====================
    
    def save_disease_probabilities(self, case_id: int, disease_results: Dict):
        """
        Save probabilities for all evaluated diseases
        
        Args:
            case_id: Clinical case ID
            disease_results: Dict from MultiDiseaseEvaluator with:
                {
                    'diseases': {
                        'tuberculose': {
                            'probability': 0.30,
                            'active_rules': ['R1'],
                            'explanation': '...'
                        },
                        ...
                    }
                }
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            for disease_id, data in disease_results['diseases'].items():
                rules_json = json.dumps(data['active_rules'])
                
                cursor.execute('''
                    INSERT INTO disease_probabilities 
                    (case_id, disease_id, probability, active_rules, explanation)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    case_id,
                    disease_id,
                    data['probability'],
                    rules_json,
                    data['explanation']
                ))
            
            conn.commit()
            conn.close()
            logger.info(f"Disease probabilities saved for case {case_id}: {len(disease_results['diseases'])} diseases")
        except Exception as e:
            logger.error(f"Error saving disease probabilities: {str(e)}")
            raise
    
    def get_disease_probabilities(self, case_id: int) -> List[Dict]:
        """
        Get all disease probabilities for a case
        
        Returns:
            List of dicts with disease_id, probability, active_rules
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT disease_id, probability, active_rules, explanation, created_at
                FROM disease_probabilities
                WHERE case_id = ?
                ORDER BY probability DESC
            ''', (case_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [
                {
                    'disease_id': row[0],
                    'probability': row[1],
                    'active_rules': json.loads(row[2]) if row[2] else [],
                    'explanation': row[3],
                    'timestamp': row[4]
                }
                for row in rows
            ]
        except Exception as e:
            logger.error(f"Error getting disease probabilities: {str(e)}")
            return []
    
    def update_primary_disease(self, case_id: int, primary_disease: str):
        """
        Update the primary disease for a case
        
        Args:
            case_id: Clinical case ID
            primary_disease: Disease ID with highest probability
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE clinical_cases 
                SET primary_disease = ?
                WHERE id = ?
            ''', (primary_disease, case_id))
            
            conn.commit()
            conn.close()
            logger.info(f"Primary disease updated for case {case_id}: {primary_disease}")
        except Exception as e:
            logger.error(f"Error updating primary disease: {str(e)}")
            raise
    
    def get_case_with_all_probabilities(self, case_id: int) -> Optional[Dict]:
        """
        Get complete case information including all disease probabilities
        
        Returns:
            Dict with case data + disease_probabilities list
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get case data
            cursor.execute('''
                SELECT id, session_id, patient_id, diagnosis, disease_id, 
                       primary_disease, probability, created_at, completed
                FROM clinical_cases
                WHERE id = ?
            ''', (case_id,))
            
            row = cursor.fetchone()
            if not row:
                conn.close()
                return None
            
            case_data = {
                'id': row[0],
                'session_id': row[1],
                'patient_id': row[2],
                'diagnosis': row[3],
                'disease_id': row[4],
                'primary_disease': row[5],
                'probability': row[6],
                'created_at': row[7],
                'completed': row[8]
            }
            
            # Get disease probabilities
            cursor.execute('''
                SELECT disease_id, probability, active_rules
                FROM disease_probabilities
                WHERE case_id = ?
                ORDER BY probability DESC
            ''', (case_id,))
            
            prob_rows = cursor.fetchall()
            conn.close()
            
            case_data['disease_probabilities'] = [
                {
                    'disease_id': row[0],
                    'probability': row[1],
                    'active_rules': json.loads(row[2]) if row[2] else []
                }
                for row in prob_rows
            ]
            
            return case_data
            
        except Exception as e:
            logger.error(f"Error getting case with probabilities: {str(e)}")
            return None
