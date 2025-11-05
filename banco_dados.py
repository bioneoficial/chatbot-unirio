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
        """Criar conexão com banco de dados"""
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Inicializar tabelas do banco de dados"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Tabela para usuários
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    phone_number TEXT UNIQUE NOT NULL,
                    first_contact TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_contact TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    message_count INTEGER DEFAULT 0
                )
            ''')
            
            # Tabela para mensagens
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
            
            # Tabela para atualizações de status de mensagens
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
            
            # Tabela para sessões clínicas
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
            
            # Tabela para casos clínicos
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
            
            # Tabela para probabilidades de doenças (suporte multi-doenças)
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
            
            # Tabela para sintomas coletados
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
            
            # Tabela para exames coletados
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
            
            # Tabela para log de decisões (trilha de auditoria)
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
            logger.info("Banco de dados inicializado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao inicializar banco de dados: {str(e)}")
            raise
    
    def save_user(self, phone_number: str):
        """Salvar ou atualizar informações do usuário"""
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
            logger.error(f"Erro ao salvar usuário: {str(e)}")
            raise
    
    def save_message(self, phone_number: str, direction: str, message_body: str, 
                     message_sid: Optional[str] = None, status: Optional[str] = None):
        """Salvar mensagem no banco de dados"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO messages (phone_number, direction, message_body, message_sid, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (phone_number, direction, message_body, message_sid, status))
            
            conn.commit()
            conn.close()
            logger.info(f"Mensagem salva: {direction} - {phone_number}")
        except Exception as e:
            logger.error(f"Erro ao salvar mensagem: {str(e)}")
            raise
    
    def save_message_status(self, message_sid: str, status: str, 
                           error_code: Optional[str] = None, 
                           error_message: Optional[str] = None):
        """Salvar atualização de status de mensagem"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO message_status (message_sid, status, error_code, error_message)
                VALUES (?, ?, ?, ?)
            ''', (message_sid, status, error_code, error_message))
            
            conn.commit()
            conn.close()
            logger.info(f"Status de mensagem salvo: {message_sid} - {status}")
        except Exception as e:
            logger.error(f"Erro ao salvar status de mensagem: {str(e)}")
            raise
    
    def get_conversation_history(self, phone_number: str, limit: int = 50) -> List[Dict]:
        """Obter histórico de conversa para número de telefone"""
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
            logger.error(f"Erro ao obter histórico de conversa: {str(e)}")
            return []
    
    def get_user_stats(self) -> Dict:
        """Obter estatísticas gerais"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Total de usuários
            cursor.execute('SELECT COUNT(*) FROM users')
            total_users = cursor.fetchone()[0]
            
            # Total de mensagens
            cursor.execute('SELECT COUNT(*) FROM messages')
            total_messages = cursor.fetchone()[0]
            
            # Mensagens hoje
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
            logger.error(f"Erro ao obter estatísticas: {str(e)}")
            return {}
    
    # ==================== MÉTODOS PARA SESSÕES CLÍNICAS ====================
    
    def criar_sessao(self, phone_number: str, patient_id: Optional[str] = None) -> int:
        """Criar nova sessão clínica"""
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
            
            logger.info(f"Sessão criada: {session_id} para {phone_number}")
            return session_id
        except Exception as e:
            logger.error(f"Erro ao criar sessão: {str(e)}")
            raise
    
    def pegar_sessao_ativa(self, phone_number: str) -> Optional[Dict]:
        """Obter sessão ativa (incompleta) para número de telefone"""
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
            logger.error(f"Erro ao obter sessão ativa: {str(e)}")
            return None
    
    def atualizar_estado_sessao(self, session_id: int, new_state: str):
        """Atualizar estado da sessão"""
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
            logger.info(f"Sessão {session_id} atualizada para estado: {new_state}")
        except Exception as e:
            logger.error(f"Erro ao atualizar estado da sessão: {str(e)}")
            raise
    
    def completar_sessao(self, session_id: int):
        """Marcar sessão como concluída"""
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
            logger.info(f"Sessão {session_id} concluída")
        except Exception as e:
            logger.error(f"Erro ao concluir sessão: {str(e)}")
            raise
    
    # ==================== MÉTODOS PARA CASOS CLÍNICOS ====================
    
    def criar_caso_clinico(self, session_id: int, patient_id: Optional[str] = None) -> int:
        """Criar novo caso clínico"""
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
            
            logger.info(f"Caso clínico criado: {case_id}")
            return case_id
        except Exception as e:
            logger.error(f"Erro ao criar caso clínico: {str(e)}")
            raise
    
    def pegar_caso_por_sessao(self, session_id: int) -> Optional[Dict]:
        """Obter caso clínico para uma sessão"""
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
            logger.error(f"Erro ao obter caso: {str(e)}")
            return None
    
    def atualizar_probabilidade_caso(self, case_id: int, probability: float):
        """Atualizar probabilidade do caso"""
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
            logger.error(f"Erro ao atualizar probabilidade: {str(e)}")
            raise
    
    def completar_caso(self, case_id: int):
        """Marcar caso como concluído"""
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
            logger.error(f"Erro ao concluir caso: {str(e)}")
            raise
    
    # ==================== MÉTODOS PARA SINTOMAS ====================
    
    def adicionar_sintoma(self, case_id: int, symptom_type: str, value: str):
        """Adicionar sintoma a um caso"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO symptoms_collected (case_id, symptom_type, value)
                VALUES (?, ?, ?)
            ''', (case_id, symptom_type, value))
            
            conn.commit()
            conn.close()
            logger.info(f"Sintoma adicionado ao caso {case_id}: {symptom_type}")
        except Exception as e:
            logger.error(f"Erro ao adicionar sintoma: {str(e)}")
            raise
    
    def pegar_sintomas(self, case_id: int) -> List[Dict]:
        """Obter todos sintomas para um caso"""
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
            logger.error(f"Erro ao obter sintomas: {str(e)}")
            return []
    
    # ==================== MÉTODOS PARA EXAMES ====================
    
    def adicionar_exame(self, case_id: int, exam_type: str, result: str):
        """Adicionar resultado de exame a um caso"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO exams_collected (case_id, exam_type, result)
                VALUES (?, ?, ?)
            ''', (case_id, exam_type, result))
            
            conn.commit()
            conn.close()
            logger.info(f"Exame adicionado ao caso {case_id}: {exam_type} = {result}")
        except Exception as e:
            logger.error(f"Erro ao adicionar exame: {str(e)}")
            raise
    
    def pegar_exames(self, case_id: int) -> List[Dict]:
        """Obter todos exames para um caso"""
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
            logger.error(f"Erro ao obter exames: {str(e)}")
            return []
    
    # ==================== LOG DE DECISÕES ====================
    
    def registrar_decisao(self, case_id: int, active_rules: List[str], probability: float, recommendation: Optional[str] = None):
        """Registrar decisão diagnóstica para trilha de auditoria"""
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
            logger.info(f"Decisão registrada para caso {case_id}: {probability}%")
        except Exception as e:
            logger.error(f"Erro ao registrar decisão: {str(e)}")
            raise
    
    # ==================== SUPORTE MULTI-DOENÇAS ====================
    
    def save_disease_probabilities(self, case_id: int, disease_results: Dict):
        """
        Salvar probabilidades para todas doenças avaliadas
        
        Args:
            case_id: ID do caso clínico
            disease_results: Dict do MultiDiseaseEvaluator com:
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
            logger.info(f"Probabilidades de doenças salvas para caso {case_id}: {len(disease_results['diseases'])} doenças")
        except Exception as e:
            logger.error(f"Erro ao salvar probabilidades de doenças: {str(e)}")
            raise
    
    def get_disease_probabilities(self, case_id: int) -> List[Dict]:
        """
        Obter todas probabilidades de doenças para um caso
        
        Returns:
            Lista de dicts com disease_id, probability, active_rules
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
            logger.error(f"Erro ao obter probabilidades de doenças: {str(e)}")
            return []
    
    def update_primary_disease(self, case_id: int, primary_disease: str):
        """
        Atualizar doença principal para um caso
        
        Args:
            case_id: ID do caso clínico
            primary_disease: ID da doença com maior probabilidade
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
            logger.info(f"Doença principal atualizada para caso {case_id}: {primary_disease}")
        except Exception as e:
            logger.error(f"Erro ao atualizar doença principal: {str(e)}")
            raise
    
    def get_case_with_all_probabilities(self, case_id: int) -> Optional[Dict]:
        """
        Obter informações completas do caso incluindo todas probabilidades de doenças
        
        Returns:
            Dict com dados do caso + lista de disease_probabilities
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Obter dados do caso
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
            
            # Obter probabilidades de doenças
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
            logger.error(f"Erro ao obter caso com probabilidades: {str(e)}")
            return None
