"""
Medical Assistant - Orquestrador Principal
Coordena todos os módulos e gerencia o fluxo de conversação
"""

import logging
from typing import Dict, Optional, Tuple
from database import Database
from session_manager import SessionManager
from entity_extractor import EntityExtractor
from rules_engine import RulesEngine
from recommendation_engine import RecommendationEngine
from whatsapp_interface import WhatsAppFormatter
from ontology import SessionState

logger = logging.getLogger(__name__)


class MedicalAssistant:
    """Assistente médico para diagnóstico de Tuberculose Pulmonar"""
    
    def __init__(self, database: Database):
        self.db = database
        self.session_manager = SessionManager(database)
        self.entity_extractor = EntityExtractor()
        self.rules_engine = RulesEngine()
        self.recommendation_engine = RecommendationEngine()
        self.formatter = WhatsAppFormatter()
        
        logger.info("Medical Assistant initialized")
    
    def process_message(self, phone_number: str, message: str) -> str:
        """
        Processa mensagem do médico e retorna resposta
        
        Esta é a função principal que orquestra todo o fluxo
        """
        try:
            # 1. Extrair entidades da mensagem
            entities = self.entity_extractor.extract_all(message)
            
            # 2. Verificar se é comando especial
            if entities['command']:
                return self._handle_command(phone_number, entities['command'])
            
            # 3. Verificar se é saudação
            if self.entity_extractor.is_greeting(message):
                return self.formatter.format_greeting()
            
            # 4. Obter ou criar sessão
            session = self.session_manager.get_or_create_session(phone_number)
            
            # 5. Processar baseado no estado atual
            current_state = SessionState(session['state'])
            
            if current_state == SessionState.INICIO:
                return self._handle_inicio(session, entities, message)
            
            elif current_state == SessionState.COLETANDO_SINTOMAS:
                return self._handle_collecting_symptoms(session, entities, message)
            
            elif current_state == SessionState.COLETANDO_EXAMES_IMAGEM:
                return self._handle_collecting_image_exams(session, entities, message)
            
            elif current_state == SessionState.COLETANDO_EXAMES_LAB:
                return self._handle_collecting_lab_exams(session, entities, message)
            
            elif current_state == SessionState.APRESENTANDO_RESULTADO:
                return self._handle_presenting_result(session, entities, message)
            
            else:
                return self.formatter.format_error_message("invalid_state")
        
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}", exc_info=True)
            return self.formatter.format_error_message("generic")
    
    def _handle_command(self, phone_number: str, command: str) -> str:
        """Processa comandos especiais"""
        if command == 'novo_caso':
            # Criar nova sessão (forçar)
            self.db.create_session(phone_number)
            return self.formatter.format_new_case_prompt()
        
        elif command == 'ajuda':
            return self.formatter.format_help_menu()
        
        elif command == 'regras':
            rules_info = self.rules_engine.get_all_rules_info()
            return self.formatter.format_rules_info(rules_info)
        
        elif command == 'resumo':
            session = self.session_manager.get_or_create_session(phone_number)
            return self._generate_current_summary(session)
        
        elif command == 'salvar':
            return self._save_and_complete(phone_number)
        
        elif command == 'cancelar':
            session = self.session_manager.get_or_create_session(phone_number)
            self.session_manager.complete_session(session['id'])
            return self.formatter.format_cancel_confirmation()
        
        return self.formatter.format_error_message("invalid_input")
    
    def _handle_inicio(self, session: Dict, entities: Dict, message: str) -> str:
        """Estado INICIO - Aguardando informações iniciais"""
        logger.info(f"Handling INICIO state. Entities: symptoms={len(entities.get('symptoms', {}))}, exams={len(entities.get('exams', {}))}")
        
        # Extrair sintomas da primeira mensagem
        if entities['symptoms']:
            # Salvar sintomas
            for symptom_id, value in entities['symptoms'].items():
                self.session_manager.add_symptom(session['id'], symptom_id, value)
            
            # Salvar exames se fornecidos junto com sintomas
            if entities['exams']:
                logger.info("Exams also provided with initial symptoms")
                for exam_id, result in entities['exams'].items():
                    self.session_manager.add_exam(session['id'], exam_id, result)
            
            # Confirmar sintomas coletados
            confirmation = self.formatter.format_symptom_confirmation(entities['symptoms'])
            
            # Mudar para coleta de sintomas
            self.session_manager.update_state(session['id'], SessionState.COLETANDO_SINTOMAS)
            
            # Verificar se todos os sintomas foram coletados
            required_symptoms = ['tosse_cronica', 'febre', 'perda_peso', 'sudorese_noturna']
            missing = self.session_manager.get_missing_symptoms(session['id'], required_symptoms)
            
            if not missing:
                # Todos sintomas coletados - verificar se há exames também
                collected_data = self.session_manager.get_collected_data(session['id'])
                has_image_exams = bool(collected_data.get('exams', {}).get('raio_x_torax') or 
                                      collected_data.get('exams', {}).get('tomografia_torax'))
                has_lab_exams = bool(any(exam_id in collected_data.get('exams', {}) 
                                        for exam_id in ['baciloscopia', 'cultura_escarro', 'igra', 'ppd']))
                
                # Avaliar regras com todos os dados coletados
                logger.info(f"All symptoms collected. Has image exams: {has_image_exams}, Has lab exams: {has_lab_exams}")
                active_rules, probability, explanation = self.rules_engine.evaluate_all_rules(collected_data)
                
                # Atualizar probabilidade
                if probability > 0:
                    self.session_manager.update_probability(session['id'], probability)
                    self.session_manager.log_decision(session['id'], active_rules, probability)
                
                # Decidir próximo estado baseado nos dados fornecidos
                if has_image_exams and has_lab_exams:
                    # Usuário forneceu tudo - ir direto para resultado
                    logger.info("Complete data provided, going to result presentation")
                    return self._transition_to_result(session['id'])
                    
                elif has_image_exams:
                    # Tem exames de imagem mas não lab - pedir lab
                    logger.info("Has image exams, asking for lab exams")
                    self.session_manager.update_state(session['id'], SessionState.COLETANDO_EXAMES_LAB)
                    response_lines = [
                        confirmation,
                        "",
                        explanation,
                        "",
                        self.formatter.format_lab_exam_question()
                    ]
                    return "\n".join(response_lines)
                    
                else:
                    # Não tem exames de imagem - perguntar
                    logger.info("No image exams, asking for them")
                    self.session_manager.update_state(session['id'], SessionState.COLETANDO_EXAMES_IMAGEM)
                    response_lines = [
                        confirmation,
                        "",
                        explanation,
                        "",
                        self.formatter.format_image_exam_question()
                    ]
                    return "\n".join(response_lines)
            else:
                # Ainda faltam sintomas - perguntar
                return confirmation + "\n\n" + self._ask_missing_symptoms(session['id'])
        
        # Extrair ID do paciente se fornecido
        if entities['patient_id']:
            logger.info(f"Patient ID: {entities['patient_id']}")
        
        # Não entendeu - pedir informação
        return self.formatter.format_new_case_prompt()
    
    def _handle_collecting_symptoms(self, session: Dict, entities: Dict, message: str) -> str:
        """Estado COLETANDO_SINTOMAS - Coletando sintomas clínicos"""
        # Processar confirmações sim/não
        confirmation = entities['confirmation']
        
        # Verificar sintomas faltantes ANTES de processar
        required_symptoms = ['tosse_cronica', 'febre', 'perda_peso', 'sudorese_noturna']
        missing = self.session_manager.get_missing_symptoms(session['id'], required_symptoms)
        
        # Se recebeu confirmação e há sintoma faltante, está respondendo à última pergunta
        if confirmation is not None and missing:
            next_symptom = missing[0]
            if confirmation:  # Sim
                self.session_manager.add_symptom(session['id'], next_symptom, 'presente')
                logger.info(f"Symptom {next_symptom} confirmed by user")
            else:  # Não
                # Não salva sintoma ausente, apenas continua
                logger.info(f"Symptom {next_symptom} denied by user")
            
            # Recalcular sintomas faltantes após salvar
            missing = self.session_manager.get_missing_symptoms(session['id'], required_symptoms)
        
        # Salvar novos sintomas extraídos do texto
        if entities['symptoms']:
            for symptom_id, value in entities['symptoms'].items():
                if not self.session_manager.has_symptom(session['id'], symptom_id):
                    self.session_manager.add_symptom(session['id'], symptom_id, value)
                    
            # Recalcular sintomas faltantes
            missing = self.session_manager.get_missing_symptoms(session['id'], required_symptoms)
        
        if missing:
            # Perguntar próximo sintoma
            return self._ask_specific_symptom(missing[0])
        
        # Todos sintomas coletados - avaliar regras e prosseguir
        response_lines = []
        
        # Avaliar regras
        collected_data = self.session_manager.get_collected_data(session['id'])
        active_rules, probability, explanation = self.rules_engine.evaluate_all_rules(collected_data)
        
        # Atualizar probabilidade
        if probability > 0:
            self.session_manager.update_probability(session['id'], probability)
            self.session_manager.log_decision(session['id'], active_rules, probability)
        
        # Mostrar resultado parcial
        if active_rules:
            response_lines.append(explanation)
            response_lines.append("")
        
        # Mudar para coleta de exames de imagem
        self.session_manager.update_state(session['id'], SessionState.COLETANDO_EXAMES_IMAGEM)
        response_lines.append(self.formatter.format_image_exam_question())
        
        return "\n".join(response_lines)
    
    def _handle_collecting_image_exams(self, session: Dict, entities: Dict, message: str) -> str:
        """Estado COLETANDO_EXAMES_IMAGEM - Coletando exames de imagem"""
        # Salvar exames encontrados
        if entities['exams']:
            for exam_id, result in entities['exams'].items():
                if exam_id in ['raio_x_torax', 'tomografia_torax']:
                    self.session_manager.add_exam(session['id'], exam_id, result)
        
        # Verificar se informou "não realizou" ou similar
        message_lower = message.lower()
        if any(phrase in message_lower for phrase in ['não realizou', 'nao realizou', 'não fez', 'nao fez']):
            # Marcar como não realizado
            self.session_manager.add_exam(session['id'], 'raio_x_torax', 'não realizado')
        
        # Avançar para exames laboratoriais
        return self._transition_to_lab_exams(session['id'])
    
    def _handle_collecting_lab_exams(self, session: Dict, entities: Dict, message: str) -> str:
        """Estado COLETANDO_EXAMES_LAB - Coletando exames laboratoriais"""
        # Salvar exames encontrados
        if entities['exams']:
            for exam_id, result in entities['exams'].items():
                if exam_id in ['igra', 'ppd', 'baciloscopia', 'cultura_escarro']:
                    self.session_manager.add_exam(session['id'], exam_id, result)
        
        # Verificar se informou "não realizou"
        message_lower = message.lower()
        if any(phrase in message_lower for phrase in ['não realizou', 'nao realizou', 'não fez', 'nao fez']):
            # Pode prosseguir mesmo sem exames lab
            pass
        
        # Avançar para apresentação de resultado
        return self._transition_to_result(session['id'])
    
    def _handle_presenting_result(self, session: Dict, entities: Dict, message: str) -> str:
        """Estado APRESENTANDO_RESULTADO - Apresentando resultado final"""
        # Se pediram para salvar
        if entities['command'] == 'salvar' or 'salvar' in message.lower():
            return self._save_and_complete(session_id=session['id'])
        
        # Se querem continuar investigação
        if 'continuar' in message.lower() or 'mais' in message.lower():
            # Voltar para coleta de exames lab
            self.session_manager.update_state(session['id'], SessionState.COLETANDO_EXAMES_LAB)
            return self.formatter.format_lab_exam_question()
        
        # Mostrar resumo novamente
        return self._generate_final_summary(session)
    
    def _ask_missing_symptoms(self, session_id: int) -> str:
        """Pergunta sobre sintomas faltantes"""
        required_symptoms = ['tosse_cronica', 'febre', 'perda_peso', 'sudorese_noturna']
        missing = self.session_manager.get_missing_symptoms(session_id, required_symptoms)
        
        if missing:
            return self._ask_specific_symptom(missing[0], is_first=True)
        
        return ""
    
    def _ask_specific_symptom(self, symptom_id: str, is_first: bool = False) -> str:
        """Pergunta sobre um sintoma específico"""
        return self.formatter.format_symptom_question(symptom_id, is_first)
    
    def _transition_to_lab_exams(self, session_id: int) -> str:
        """Transição para coleta de exames laboratoriais"""
        # Avaliar regras novamente
        collected_data = self.session_manager.get_collected_data(session_id)
        active_rules, probability, explanation = self.rules_engine.evaluate_all_rules(collected_data)
        
        # Atualizar probabilidade
        if probability > 0:
            self.session_manager.update_probability(session_id, probability)
            self.session_manager.log_decision(session_id, active_rules, probability)
        
        # Mudar estado
        self.session_manager.update_state(session_id, SessionState.COLETANDO_EXAMES_LAB)
        
        # Resposta
        lines = []
        if active_rules:
            lines.append(explanation)
            lines.append("")
        
        lines.append(self.formatter.format_lab_exam_question())
        
        return "\n".join(lines)
    
    def _transition_to_result(self, session_id: int) -> str:
        """Transição para apresentação de resultado"""
        # Avaliar regras finais
        collected_data = self.session_manager.get_collected_data(session_id)
        active_rules, probability, explanation = self.rules_engine.evaluate_all_rules(collected_data)
        
        # Atualizar probabilidade
        if probability > 0:
            self.session_manager.update_probability(session_id, probability)
        
        # Gerar recomendações
        recommendations = self.recommendation_engine.get_recommendations(
            active_rules, collected_data, probability
        )
        recs_text = self.recommendation_engine.format_recommendations(recommendations)
        
        # Logar decisão final
        self.session_manager.log_decision(
            session_id, active_rules, probability, 
            recommendation=recs_text
        )
        
        # Mudar estado
        self.session_manager.update_state(session_id, SessionState.APRESENTANDO_RESULTADO)
        
        # Resposta
        lines = [
            "📊 RESULTADO FINAL\n",
            explanation,
            "",
            recs_text,
            "",
            "Deseja SALVAR o caso ou CONTINUAR a investigação?"
        ]
        
        return "\n".join(lines)
    
    def _generate_current_summary(self, session: Dict) -> str:
        """Gera resumo do estado atual"""
        collected_data = self.session_manager.get_collected_data(session['id'])
        active_rules, probability, _ = self.rules_engine.evaluate_all_rules(collected_data)
        
        return self.formatter.format_case_summary(session, active_rules, probability)
    
    def _generate_final_summary(self, session: Dict) -> str:
        """Gera resumo final do caso"""
        collected_data = self.session_manager.get_collected_data(session['id'])
        active_rules, probability, explanation = self.rules_engine.evaluate_all_rules(collected_data)
        
        recommendations = self.recommendation_engine.get_recommendations(
            active_rules, collected_data, probability
        )
        recs_text = self.recommendation_engine.format_recommendations(recommendations)
        
        return f"{explanation}\n\n{recs_text}\n\nDigite SALVAR para finalizar."
    
    def _save_and_complete(self, phone_number: str = None, session_id: int = None) -> str:
        """Salva e finaliza o caso"""
        if session_id:
            session = {'id': session_id}
        elif phone_number:
            session = self.session_manager.get_or_create_session(phone_number)
        else:
            return self.formatter.format_error_message("no_session")
        
        # Obter probabilidade final
        case = self.db.get_case_by_session(session['id'])
        probability = case['probability'] if case else 0.0
        case_id = case['id'] if case else 0
        
        # Completar sessão
        self.session_manager.complete_session(session['id'])
        
        return self.formatter.format_save_confirmation(case_id, probability)
