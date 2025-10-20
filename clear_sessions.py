"""
Script para limpar sessões antigas com estado inválido
Execute este script para corrigir sessões criadas antes da correção do bug
"""

import sqlite3
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def clear_invalid_sessions():
    """Limpa sessões com estados inválidos"""
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        # Verificar sessões com estado inválido
        cursor.execute("SELECT id, phone_number, state FROM sessions WHERE state = 'INICIO'")
        invalid_sessions = cursor.fetchall()
        
        if invalid_sessions:
            logger.info(f"Encontradas {len(invalid_sessions)} sessões com estado inválido")
            for session_id, phone, state in invalid_sessions:
                logger.info(f"  - Session {session_id}: {phone} (state: {state})")
            
            # Atualizar para o valor correto
            cursor.execute("UPDATE sessions SET state = 'inicio' WHERE state = 'INICIO'")
            updated = cursor.rowcount
            conn.commit()
            logger.info(f"✅ {updated} sessões corrigidas!")
        else:
            logger.info("Nenhuma sessão inválida encontrada")
        
        # Opcionalmente, limpar todas as sessões incompletas
        cursor.execute("SELECT COUNT(*) FROM sessions WHERE completed = 0")
        incomplete = cursor.fetchone()[0]
        
        if incomplete > 0:
            logger.info(f"\nExistem {incomplete} sessões incompletas.")
            choice = input("Deseja limpar todas as sessões incompletas? (s/n): ")
            
            if choice.lower() == 's':
                cursor.execute("DELETE FROM sessions WHERE completed = 0")
                deleted = cursor.rowcount
                conn.commit()
                logger.info(f"✅ {deleted} sessões incompletas removidas!")
        
        conn.close()
        
    except Exception as e:
        logger.error(f"Erro ao limpar sessões: {str(e)}")
        raise

if __name__ == "__main__":
    print("🔧 Limpando sessões inválidas...\n")
    clear_invalid_sessions()
    print("\n✅ Concluído!")
