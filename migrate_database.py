"""
Database Migration Script
Atualiza banco de dados existente para suportar múltiplas doenças
"""

import sqlite3
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def migrate_database(db_name='chatbot.db'):
    """
    Migra banco de dados para suportar sistema multi-doenças
    
    Adiciona:
    - disease_id e primary_disease em clinical_cases
    - tabela disease_probabilities
    """
    try:
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        
        logger.info(f"🔧 Iniciando migração do banco {db_name}...")
        
        # 1. Verificar se colunas já existem
        cursor.execute("PRAGMA table_info(clinical_cases)")
        columns = [col[1] for col in cursor.fetchall()]
        
        # 2. Adicionar disease_id se não existir
        if 'disease_id' not in columns:
            logger.info("Adicionando coluna disease_id...")
            cursor.execute('''
                ALTER TABLE clinical_cases 
                ADD COLUMN disease_id TEXT
            ''')
            logger.info("✅ Coluna disease_id adicionada")
        else:
            logger.info("⏭️  Coluna disease_id já existe")
        
        # 3. Adicionar primary_disease se não existir
        if 'primary_disease' not in columns:
            logger.info("Adicionando coluna primary_disease...")
            cursor.execute('''
                ALTER TABLE clinical_cases 
                ADD COLUMN primary_disease TEXT
            ''')
            logger.info("✅ Coluna primary_disease adicionada")
        else:
            logger.info("⏭️  Coluna primary_disease já existe")
        
        # 4. Criar tabela disease_probabilities se não existir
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
        logger.info("✅ Tabela disease_probabilities criada/verificada")
        
        # 5. Migrar dados existentes (definir tuberculose como padrão)
        cursor.execute('''
            UPDATE clinical_cases 
            SET disease_id = 'tuberculose', primary_disease = 'tuberculose'
            WHERE disease_id IS NULL OR disease_id = ''
        ''')
        migrated = cursor.rowcount
        if migrated > 0:
            logger.info(f"✅ {migrated} casos migrados com disease_id='tuberculose'")
        
        conn.commit()
        conn.close()
        
        logger.info("✅ Migração concluída com sucesso!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro na migração: {str(e)}")
        return False


def verify_migration(db_name='chatbot.db'):
    """Verifica se migração foi bem-sucedida"""
    try:
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        
        logger.info("\n🔍 Verificando migração...")
        
        # Verificar estrutura clinical_cases
        cursor.execute("PRAGMA table_info(clinical_cases)")
        columns = [col[1] for col in cursor.fetchall()]
        
        checks = {
            'disease_id': 'disease_id' in columns,
            'primary_disease': 'primary_disease' in columns
        }
        
        for col, exists in checks.items():
            status = "✅" if exists else "❌"
            logger.info(f"{status} Coluna {col}: {'OK' if exists else 'FALTANDO'}")
        
        # Verificar tabela disease_probabilities
        cursor.execute('''
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='disease_probabilities'
        ''')
        table_exists = cursor.fetchone() is not None
        status = "✅" if table_exists else "❌"
        logger.info(f"{status} Tabela disease_probabilities: {'OK' if table_exists else 'FALTANDO'}")
        
        # Estatísticas
        cursor.execute("SELECT COUNT(*) FROM clinical_cases")
        total_cases = cursor.fetchone()[0]
        logger.info(f"\n📊 Total de casos: {total_cases}")
        
        if total_cases > 0:
            cursor.execute("SELECT COUNT(*) FROM clinical_cases WHERE disease_id IS NOT NULL")
            with_disease = cursor.fetchone()[0]
            logger.info(f"   Casos com disease_id: {with_disease}/{total_cases}")
        
        conn.close()
        
        all_ok = all(checks.values()) and table_exists
        if all_ok:
            logger.info("\n✅ Migração verificada com sucesso!")
        else:
            logger.warning("\n⚠️  Migração incompleta")
        
        return all_ok
        
    except Exception as e:
        logger.error(f"❌ Erro na verificação: {str(e)}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("  🏗️  MIGRAÇÃO DE BANCO DE DADOS - MULTI-DOENÇAS")
    print("=" * 60)
    print()
    
    # Executar migração
    success = migrate_database()
    
    if success:
        # Verificar migração
        verify_migration()
    
    print()
    print("=" * 60)
