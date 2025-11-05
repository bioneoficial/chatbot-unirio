"""
Session Manager - Gerencia o estado das conversas clínicas
Mantém contexto entre mensagens do médico
"""

import logging
from typing import Optional, Dict, List
from banco_dados import BancoDados
from ontologia import EstadoSessao

logger = logging.getLogger(__name__)


class GerenciadorSessao:
    """Gerencia sessões de diagnóstico com médicos"""
    
    def __init__(self, banco: BancoDados):
        self.banco = banco
    
    def obter_ou_criar_sessao(self, phone_number: str) -> Dict:
        """
        Obtém sessão ativa ou cria nova
        
        Returns:
            Dict com: id, patient_id, state, case_id, collected_data
        """
        # Tentar obter sessão ativa
        session = self.banco.pegar_sessao_ativa(phone_number)
        
        if session:
            logger.info(f"Retrieved active session {session['id']} for {phone_number}")
            
            # Carregar caso clínico associado
            case = self.banco.pegar_caso_por_sessao(session['id'])
            
            if case:
                session['case_id'] = case['id']
                session['probability'] = case['probability']
                
                # Carregar dados coletados
                symptoms = self.banco.pegar_sintomas(case['id'])
                exams = self.banco.pegar_exames(case['id'])
                
                session['collected_data'] = {
                    'symptoms': {s['symptom_type']: s['value'] for s in symptoms},
                    'exams': {e['exam_type']: e['result'] for e in exams}
                }
            else:
                session['case_id'] = None
                session['collected_data'] = {'symptoms': {}, 'exams': {}}
            
            return session
        
        # Criar nova sessão
        logger.info(f"Creating new session for {phone_number}")
        session_id = self.banco.criar_sessao(phone_number)
        
        return {
            'id': session_id,
            'patient_id': None,
            'state': EstadoSessao.INICIO.value,
            'case_id': None,
            'probability': None,
            'collected_data': {
                'symptoms': {},
                'exams': {}
            }
        }
    
    def atualizar_estado(self, session_id: int, new_state: EstadoSessao):
        """Atualiza o estado da sessão"""
        self.banco.atualizar_estado_sessao(session_id, new_state.value)
        logger.info(f"Session {session_id} -> {new_state.value}")
    
    def garantir_caso_existe(self, session_id: int, patient_id: Optional[str] = None) -> int:
        """
        Garante que existe um caso clínico para a sessão
        
        Returns:
            case_id
        """
        case = self.banco.pegar_caso_por_sessao(session_id)
        
        if case:
            return case['id']
        
        # Criar novo caso
        case_id = self.banco.criar_caso_clinico(session_id, patient_id)
        logger.info(f"Created clinical case {case_id} for session {session_id}")
        return case_id
    
    def adicionar_sintoma(self, session_id: int, symptom_type: str, value: str):
        """Adiciona um sintoma ao caso"""
        case_id = self.garantir_caso_existe(session_id)
        self.banco.adicionar_sintoma(case_id, symptom_type, value)
    
    def adicionar_exame(self, session_id: int, exam_type: str, result: str):
        """Adiciona um exame ao caso"""
        case_id = self.garantir_caso_existe(session_id)
        self.banco.adicionar_exame(case_id, exam_type, result)
    
    def obter_dados_coletados(self, session_id: int) -> Dict:
        """
        Obtém todos os dados coletados da sessão
        
        Returns:
            Dict com symptoms e exams
        """
        case = self.banco.pegar_caso_por_sessao(session_id)
        
        if not case:
            return {'symptoms': {}, 'exams': {}}
        
        symptoms = self.banco.pegar_sintomas(case['id'])
        exams = self.banco.pegar_exames(case['id'])
        
        return {
            'symptoms': {s['symptom_type']: s['value'] for s in symptoms},
            'exams': {e['exam_type']: e['result'] for e in exams}
        }
    
    def atualizar_probabilidade(self, session_id: int, probability: float):
        """Atualiza a probabilidade do diagnóstico"""
        case = self.banco.pegar_caso_por_sessao(session_id)
        if case:
            self.banco.atualizar_probabilidade_caso(case['id'], probability)
    
    def registrar_decisao(self, session_id: int, active_rules: List[str], 
                    probability: float, recommendation: Optional[str] = None):
        """Registra uma decisão diagnóstica"""
        case = self.banco.pegar_caso_por_sessao(session_id)
        if case:
            self.banco.registrar_decisao(case['id'], active_rules, probability, recommendation)
    
    def finalizar_sessao(self, session_id: int):
        """Finaliza a sessão e o caso"""
        case = self.banco.pegar_caso_por_sessao(session_id)
        if case:
            self.banco.completar_caso(case['id'])
        self.banco.completar_sessao(session_id)
        logger.info(f"Session {session_id} completed")
    
    def tem_sintoma(self, session_id: int, symptom_type: str) -> bool:
        """Verifica se um sintoma já foi coletado"""
        data = self.obter_dados_coletados(session_id)
        return symptom_type in data['symptoms']
    
    def tem_exame(self, session_id: int, exam_type: str) -> bool:
        """Verifica se um exame já foi coletado"""
        data = self.obter_dados_coletados(session_id)
        return exam_type in data['exams']
    
    def obter_sintomas_faltantes(self, session_id: int, required_symptoms: List[str]) -> List[str]:
        """Retorna sintomas que ainda faltam coletar"""
        data = self.obter_dados_coletados(session_id)
        return [s for s in required_symptoms if s not in data['symptoms']]
    
    def obter_resumo_sessao(self, session_id: int) -> Dict:
        """Retorna um resumo completo da sessão"""
        session = self.banco.pegar_sessao_ativa(phone_number=None)  # Buscar por ID
        case = self.banco.pegar_caso_por_sessao(session_id)
        data = self.obter_dados_coletados(session_id)
        
        return {
            'session_id': session_id,
            'state': session['state'] if session else None,
            'case_id': case['id'] if case else None,
            'probability': case['probability'] if case else None,
            'collected_data': data
        }
