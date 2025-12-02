"""
Medical Assistant - Orquestrador Principal
Coordena todos os módulos e gerencia o fluxo de conversação
"""

import logging
from typing import Dict, Optional, Tuple, List
from banco_dados import BancoDados
from gerenciador_sessao import GerenciadorSessao
from extrator_entidades import ExtratorEntidades
from motor_regras import MotorRegras, AvaliadorMultiDoencas
from motor_recomendacoes import MotorRecomendacoes, MotorRecomendacoesPneumonia, MotorRecomendacoesAsma
from interface_whatsapp import FormatadorWhatsApp
from interface_telegram import FormatadorTelegram
from ontologia import EstadoSessao, SISTEMA_MULTI_DOENCAS

logger = logging.getLogger(__name__)


class AssistenteMedico:
    """Assistente médico para diagnóstico Multi-Doenças (TB, Pneumonia, Asma)"""
    
    def __init__(self, banco: BancoDados):
        self.banco = banco
        self.gerenciador_sessao = GerenciadorSessao(self.banco)
        self.extrator_entidades = ExtratorEntidades()
        
        # Multi-disease evaluation
        self.avaliador_multi_doencas = AvaliadorMultiDoencas()
        
        # Legacy support for TB
        self.motor_regras = MotorRegras()
        
        # Recommendation engines for each disease
        self.motores_recomendacao = {
            'tuberculose': MotorRecomendacoes(),
            'pneumonia': MotorRecomendacoesPneumonia(),
            'asma': MotorRecomendacoesAsma()
        }
        self.formatador_whatsapp = FormatadorWhatsApp()
        self.formatador_telegram = FormatadorTelegram()
        self._formatador = self.formatador_whatsapp
        
        logger.info("Medical Assistant initialized (Multi-Disease System)")
    
    def process_message(self, phone_number: str, message: str, canal: str = "whatsapp") -> str:
        """
        Processa mensagem do médico e retorna resposta
        
        Esta é a função principal que orquestra todo o fluxo
        Multi-disease evaluation support
        """
        try:
            if canal == "telegram":
                self._formatador = self.formatador_telegram
            else:
                self._formatador = self.formatador_whatsapp
            # 1. Extrair entidades da mensagem (multi-disease)
            entities = self.extrator_entidades.extrair_tudo(message)
            
            # 2. Verificar se é comando especial
            if entities['command']:
                return self._handle_command(phone_number, entities['command'])
            
            # 3. Verificar se é saudação
            if self.extrator_entidades.is_saudacao(message):
                return self._formatador.formatar_saudacao()
            
            # 4. Obter ou criar sessão
            session = self.gerenciador_sessao.obter_ou_criar_sessao(phone_number)
            
            # 5. Processar baseado no estado atual
            current_state = EstadoSessao(session['state'])
            
            if current_state == EstadoSessao.INICIO:
                return self._handle_inicio(session, entities, message)
            
            elif current_state == EstadoSessao.COLETANDO_SINTOMAS:
                return self._handle_collecting_symptoms(session, entities, message)
            
            elif current_state == EstadoSessao.COLETANDO_EXAMES_IMAGEM:
                return self._handle_collecting_image_exams(session, entities, message)
            
            elif current_state == EstadoSessao.COLETANDO_EXAMES_LAB:
                return self._handle_collecting_lab_exams(session, entities, message)
            
            elif current_state == EstadoSessao.APRESENTANDO_RESULTADO:
                return self._handle_presenting_result(session, entities, message)
            
            else:
                return self._formatador.formatar_mensagem_erro("invalid_state")
        
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}", exc_info=True)
            return self._formatador.formatar_mensagem_erro("generic")
    
    def _handle_command(self, phone_number: str, command: str) -> str:
        """Processa comandos especiais"""
        if command == 'novo_caso':
            # Criar nova sessão (forçar)
            self.banco.criar_sessao(phone_number)
            return self._formatador.formatar_prompt_novo_caso()
        
        elif command == 'ajuda':
            return self._formatador.formatar_menu_ajuda()
        
        elif command == 'regras':
            # Multi-disease rules info
            rules_info = self._get_multi_disease_rules_info()
            return rules_info
        
        elif command == 'resumo':
            session = self.gerenciador_sessao.obter_ou_criar_sessao(phone_number)
            return self._generate_current_summary(session)
        
        elif command == 'salvar':
            return self._save_and_complete(phone_number)
        
        elif command == 'cancelar':
            session = self.gerenciador_sessao.obter_ou_criar_sessao(phone_number)
            self.gerenciador_sessao.finalizar_sessao(session['id'])
            return self._formatador.formatar_confirmacao_cancelamento()
        
        return self._formatador.formatar_mensagem_erro("invalid_input")
    
    def _handle_inicio(self, session: Dict, entities: Dict, message: str) -> str:
        """Estado INICIO - Aguardando informações iniciais"""
        logger.info(f"Handling INICIO state. Entities: symptoms={len(entities.get('symptoms', {}))}, exams={len(entities.get('exams', {}))}")
        
        # Extrair sintomas da primeira mensagem
        if entities['symptoms']:
            # Salvar sintomas
            for symptom_id, value in entities['symptoms'].items():
                self.gerenciador_sessao.adicionar_sintoma(session['id'], symptom_id, value)
            
            # Salvar exames se fornecidos junto com sintomas
            if entities['exams']:
                logger.info("Exams also provided with initial symptoms")
                for exam_id, result in entities['exams'].items():
                    self.gerenciador_sessao.adicionar_exame(session['id'], exam_id, result)
            
            # Confirmar sintomas coletados
            confirmation = self._formatador.formatar_confirmacao_sintomas(entities['symptoms'])
            
            # Mudar para coleta de sintomas
            self.gerenciador_sessao.atualizar_estado(session['id'], EstadoSessao.COLETANDO_SINTOMAS)
            
            # Verificar se todos os sintomas foram coletados
            required_symptoms = ['tosse_cronica', 'febre', 'perda_peso', 'sudorese_noturna']
            missing = self.gerenciador_sessao.obter_sintomas_faltantes(session['id'], required_symptoms)
            
            if not missing:
                # Todos sintomas coletados - verificar se há exames também
                collected_data = self.gerenciador_sessao.obter_dados_coletados(session['id'])
                has_image_exams = bool(collected_data.get('exams', {}).get('raio_x_torax') or 
                                      collected_data.get('exams', {}).get('tomografia_torax'))
                has_lab_exams = bool(any(exam_id in collected_data.get('exams', {}) 
                                        for exam_id in ['baciloscopia', 'cultura_escarro', 'igra', 'ppd']))
                
                # Avaliar regras com todos os dados coletados
                logger.info(f"All symptoms collected. Has image exams: {has_image_exams}, Has lab exams: {has_lab_exams}")
                active_rules, probability, explanation = self.motor_regras.avaliar_todas_regras(collected_data)
                
                # Atualizar probabilidade
                if probability > 0:
                    self.gerenciador_sessao.atualizar_probabilidade(session['id'], probability)
                    self.gerenciador_sessao.registrar_decisao(session['id'], active_rules, probability)
                
                # Decidir próximo estado baseado nos dados fornecidos
                if has_image_exams and has_lab_exams:
                    # Usuário forneceu tudo - ir direto para resultado
                    logger.info("Complete data provided, going to result presentation")
                    return self._transition_to_result(session['id'])
                    
                elif has_image_exams:
                    # Tem exames de imagem mas não lab - pedir lab
                    logger.info("Has image exams, asking for lab exams")
                    self.gerenciador_sessao.atualizar_estado(session['id'], EstadoSessao.COLETANDO_EXAMES_LAB)
                    response_lines = [
                        confirmation,
                        "",
                        explanation,
                        "",
                        self._formatador.formatar_pergunta_exame_laboratorio()
                    ]
                    return "\n".join(response_lines)
                    
                else:
                    # Não tem exames de imagem - perguntar
                    logger.info("No image exams, asking for them")
                    self.gerenciador_sessao.atualizar_estado(session['id'], EstadoSessao.COLETANDO_EXAMES_IMAGEM)
                    response_lines = [
                        confirmation,
                        "",
                        explanation,
                        "",
                        self._formatador.formatar_pergunta_exame_imagem()
                    ]
                    return "\n".join(response_lines)
            else:
                # Ainda faltam sintomas - perguntar
                return confirmation + "\n\n" + self._ask_missing_symptoms(session['id'])
        
        # Extrair ID do paciente se fornecido
        if entities['patient_id']:
            logger.info(f"Patient ID: {entities['patient_id']}")
        
        # Não entendeu - pedir informação
        return self._formatador.formatar_prompt_novo_caso()
    
    def _handle_collecting_symptoms(self, session: Dict, entities: Dict, message: str) -> str:
        """Estado COLETANDO_SINTOMAS - Coletando sintomas clínicos"""
        # Processar confirmações sim/não
        confirmation = entities['confirmation']
        
        # Verificar sintomas faltantes ANTES de processar
        required_symptoms = ['tosse_cronica', 'febre', 'perda_peso', 'sudorese_noturna']
        missing = self.gerenciador_sessao.obter_sintomas_faltantes(session['id'], required_symptoms)
        
        # Se recebeu confirmação e há sintoma faltante, está respondendo à última pergunta
        if confirmation is not None and missing:
            next_symptom = missing[0]
            if confirmation:  # Sim
                self.gerenciador_sessao.adicionar_sintoma(session['id'], next_symptom, 'presente')
                logger.info(f"Symptom {next_symptom} confirmed by user")
            else:  # Não
                # CRITICAL FIX: Salvar como ausente para não perguntar novamente
                self.gerenciador_sessao.adicionar_sintoma(session['id'], next_symptom, 'ausente')
                logger.info(f"Symptom {next_symptom} denied by user - saved as 'ausente'")
            
            # Recalcular sintomas faltantes após salvar
            missing = self.gerenciador_sessao.obter_sintomas_faltantes(session['id'], required_symptoms)
        
        # CRITICAL FIX: Processar durações específicas (ex: "2 semanas", "1 mês")
        # Se usuário informou duração mas não detectou confirmação
        elif confirmation is None and missing:
            mensagem_minuscula = message.lower()
            # Detectar padrões de duração curta para tosse
            if 'tosse_cronica' in missing:
                import re
                duration_match = re.search(r'(\d+)\s*(semana|dia|mês|mes)', mensagem_minuscula)
                if duration_match:
                    num = int(duration_match.group(1))
                    unit = duration_match.group(2)
                    
                    # Converter para semanas
                    weeks = num
                    if 'dia' in unit:
                        weeks = num / 7
                    elif 'mês' in unit or 'mes' in unit:
                        weeks = num * 4
                    
                    if weeks < 3:
                        # Tosse < 3 semanas = não é crônica
                        self.gerenciador_sessao.adicionar_sintoma(session['id'], 'tosse_cronica', f'{message} (< 3 semanas)')
                        logger.info(f"Short duration cough detected: {weeks} weeks - marked as not chronic")
                        missing = self.gerenciador_sessao.obter_sintomas_faltantes(session['id'], required_symptoms)
                    elif weeks >= 3:
                        # Tosse >= 3 semanas = é crônica
                        self.gerenciador_sessao.adicionar_sintoma(session['id'], 'tosse_cronica', f'{num} {unit}')
                        logger.info(f"Chronic cough detected: {weeks} weeks")
                        missing = self.gerenciador_sessao.obter_sintomas_faltantes(session['id'], required_symptoms)
        
        # Salvar novos sintomas extraídos do texto
        if entities['symptoms']:
            for symptom_id, value in entities['symptoms'].items():
                if not self.gerenciador_sessao.tem_sintoma(session['id'], symptom_id):
                    self.gerenciador_sessao.adicionar_sintoma(session['id'], symptom_id, value)
                    
            # Recalcular sintomas faltantes
            missing = self.gerenciador_sessao.obter_sintomas_faltantes(session['id'], required_symptoms)
        
        if missing:
            # Perguntar próximo sintoma
            return self._ask_specific_symptom(missing[0])
        
        # Todos sintomas coletados - avaliar TODAS AS DOENÇAS
        response_lines = []
        
        # Avaliar multi-doenças
        results = self._evaluate_multi_disease(session['id'])
        most_likely = results['most_likely']
        most_likely_prob = results['diseases'][most_likely]['probability']
        
        # Atualizar probabilidade da doença mais provável
        if most_likely_prob > 0:
            self.gerenciador_sessao.atualizar_probabilidade(session['id'], most_likely_prob)
            self.gerenciador_sessao.registrar_decisao(
                session['id'], 
                results['diseases'][most_likely]['active_rules'], 
                most_likely_prob
            )
        
        # Mostrar avaliação multi-doenças (resumida)
        disease_data = results['diseases'][most_likely]
        response_lines.append(f"📊 AVALIAÇÃO INICIAL - {disease_data['emoji']} {disease_data['name']}")
        response_lines.append(f"📈 Probabilidade: {int(most_likely_prob*100)}%")
        
        if most_likely_prob >= 0.30:
            response_lines.append("🟡 SUSPEITA INICIAL")
        response_lines.append("")
        
        # Mudar para coleta de exames de imagem
        self.gerenciador_sessao.atualizar_estado(session['id'], EstadoSessao.COLETANDO_EXAMES_IMAGEM)
        response_lines.append(self._formatador.formatar_pergunta_exame_imagem())
        
        return "\n".join(response_lines)
    
    def _handle_collecting_image_exams(self, session: Dict, entities: Dict, message: str) -> str:
        """Estado COLETANDO_EXAMES_IMAGEM - Coletando exames de imagem"""
        # Salvar exames encontrados
        if entities['exams']:
            for exam_id, result in entities['exams'].items():
                if exam_id in ['raio_x_torax', 'tomografia_torax']:
                    self.gerenciador_sessao.adicionar_exame(session['id'], exam_id, result)
        
        # Verificar se informou "não realizou" ou similar
        mensagem_minuscula = message.lower()
        if any(phrase in mensagem_minuscula for phrase in ['não realizou', 'nao realizou', 'não fez', 'nao fez']):
            # Marcar como não realizado
            self.gerenciador_sessao.adicionar_exame(session['id'], 'raio_x_torax', 'não realizado')
        
        # Avançar para exames laboratoriais
        return self._transition_to_lab_exams(session['id'])
    
    def _handle_collecting_lab_exams(self, session: Dict, entities: Dict, message: str) -> str:
        """
        Estado COLETANDO_EXAMES_LAB - Coletando exames laboratoriais
        MULTI-DISEASE: Aceita QUALQUER exame das 3 doenças
        """
        # CRITICAL FIX: Salvar TODOS os exames encontrados (não apenas TB)
        if entities['exams']:
            for exam_id, result in entities['exams'].items():
                self.gerenciador_sessao.adicionar_exame(session['id'], exam_id, result)
                logger.info(f"💾 Exam saved: {exam_id} = {result}")
        
        # Verificar se informou "não realizou"
        mensagem_minuscula = message.lower()
        if any(phrase in mensagem_minuscula for phrase in ['não realizou', 'nao realizou', 'não fez', 'nao fez']):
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
            self.gerenciador_sessao.atualizar_estado(session['id'], EstadoSessao.COLETANDO_EXAMES_LAB)
            return self._formatador.formatar_pergunta_exame_laboratorio()
        
        # Mostrar resumo novamente
        return self._generate_final_summary(session)
    
    def _ask_missing_symptoms(self, session_id: int) -> str:
        """Pergunta sobre sintomas faltantes"""
        required_symptoms = ['tosse_cronica', 'febre', 'perda_peso', 'sudorese_noturna']
        missing = self.gerenciador_sessao.obter_sintomas_faltantes(session_id, required_symptoms)
        
        if missing:
            return self._ask_specific_symptom(missing[0], is_first=True)
        
        return ""
    
    def _ask_specific_symptom(self, symptom_id: str, is_first: bool = False) -> str:
        """Pergunta sobre um sintoma específico"""
        return self._formatador.formatar_pergunta_sintoma(symptom_id, is_first)
    
    def _transition_to_lab_exams(self, session_id: int) -> str:
        """Transição para coleta de exames laboratoriais"""
        # Avaliar multi-doenças após exames de imagem
        results = self._evaluate_multi_disease(session_id)
        most_likely = results['most_likely']
        most_likely_data = results['diseases'][most_likely]
        most_likely_prob = most_likely_data['probability']
        
        # Atualizar probabilidade
        if most_likely_prob > 0:
            self.gerenciador_sessao.atualizar_probabilidade(session_id, most_likely_prob)
            self.gerenciador_sessao.registrar_decisao(
                session_id, 
                most_likely_data['active_rules'], 
                most_likely_prob
            )
        
        # Mudar estado
        self.gerenciador_sessao.atualizar_estado(session_id, EstadoSessao.COLETANDO_EXAMES_LAB)
        
        # Resposta com avaliação parcial
        lines = []
        lines.append(f"📊 AVALIAÇÃO PARCIAL - {most_likely_data['emoji']} {most_likely_data['name']}")
        lines.append(f"📈 Probabilidade: {int(most_likely_prob*100)}%")
        
        if most_likely_prob >= 0.70:
            lines.append("⚠️ ALTA SUSPEITA CLÍNICA")
        elif most_likely_prob >= 0.30:
            lines.append("🟡 SUSPEITA MODERADA")
        
        lines.append("")
        lines.append(self._formatador.formatar_pergunta_exame_laboratorio())
        
        return "\n".join(lines)
    
    def _transition_to_result(self, session_id: int) -> str:
        """Transição para apresentação de resultado"""
        # Avaliar TODAS AS DOENÇAS para resultado final
        results = self._evaluate_multi_disease(session_id)
        most_likely = results['most_likely']
        most_likely_data = results['diseases'][most_likely]
        most_likely_prob = most_likely_data['probability']
        
        # Atualizar probabilidade
        if most_likely_prob > 0:
            self.gerenciador_sessao.atualizar_probabilidade(session_id, most_likely_prob)
            self.gerenciador_sessao.registrar_decisao(
                session_id, 
                most_likely_data['active_rules'], 
                most_likely_prob
            )
        
        # Mudar estado
        self.gerenciador_sessao.atualizar_estado(session_id, EstadoSessao.APRESENTANDO_RESULTADO)
        
        # Apresentar resultado multi-doenças
        presentation = self._present_multi_disease_results(session_id, results)
        
        return presentation + "\n\nDeseja SALVAR o caso ou CONTINUAR a investigação?"
    
    def _generate_current_summary(self, session: Dict) -> str:
        """Gera resumo do estado atual"""
        collected_data = self.gerenciador_sessao.obter_dados_coletados(session['id'])
        active_rules, probability, _ = self.motor_regras.avaliar_todas_regras(collected_data)
        
        return self._formatador.formatar_resumo_caso(session, active_rules, probability)
    
    def _generate_final_summary(self, session: Dict) -> str:
        """Gera resumo final do caso"""
        collected_data = self.gerenciador_sessao.obter_dados_coletados(session['id'])
        active_rules, probability, explanation = self.motor_regras.avaliar_todas_regras(collected_data)
        
        recommendations = self.motores_recomendacao['tuberculose'].obter_recomendacoes(
            active_rules, collected_data, probability
        )
        recs_text = self.motores_recomendacao['tuberculose'].formatar_recomendacoes(recommendations)
        
        return f"{explanation}\n\n{recs_text}\n\nDigite SALVAR para finalizar."
    
    def _save_and_complete(self, phone_number: str = None, session_id: int = None) -> str:
        """Salva e finaliza o caso"""
        if session_id:
            session = {'id': session_id}
        elif phone_number:
            session = self.gerenciador_sessao.obter_ou_criar_sessao(phone_number)
        else:
            return self._formatador.formatar_mensagem_erro("no_session")
        
        # Obter probabilidade final
        case = self.banco.pegar_caso_por_sessao(session['id'])
        probability = case['probability'] if case else 0.0
        case_id = case['id'] if case else 0
        
        # Completar sessão
        self.gerenciador_sessao.finalizar_sessao(session['id'])
        
        return self._formatador.formatar_confirmacao_salvamento(case_id, probability)
    
    # ==================== MULTI-DISEASE SUPPORT ====================
    
    def _evaluate_multi_disease(self, session_id: int) -> Dict:
        """
        Avalia todas as doenças simultaneamente
        
        Returns:
            Dict com resultados de MultiDiseaseEvaluator
        """
        collected_data = self.gerenciador_sessao.obter_dados_coletados(session_id)
        results = self.avaliador_multi_doencas.avaliar_todas_doencas(collected_data)
        
        # Log results
        logger.info(f"Multi-disease evaluation: most_likely={results['most_likely']}")
        for disease_id, data in results['diseases'].items():
            logger.info(f"  {disease_id}: {data['probability']*100:.0f}% (rules: {data['active_rules']})")
        
        return results
    
    def _present_multi_disease_results(self, session_id: int, results: Dict) -> str:
        """
        Apresenta resultados multi-doenças formatados para WhatsApp
        
        Args:
            session_id: ID da sessão
            results: Resultados do MultiDiseaseEvaluator
        
        Returns:
            Texto formatado para WhatsApp
        """
        lines = ["📊 AVALIAÇÃO MULTI-DOENÇAS\n"]
        
        # Ordenar doenças por probabilidade
        sorted_diseases = results['sorted_diseases']
        
        # Apresentar cada doença com emoji e categoria
        for disease_id, prob in sorted_diseases:
            disease_data = results['diseases'][disease_id]
            emoji = disease_data['emoji']
            
            # Determinar categoria por cor
            if prob >= 0.70:
                color = "🔴"
                category = "ALTA SUSPEITA CLÍNICA"
            elif prob >= 0.30:
                color = "🟡"
                category = "SUSPEITA MODERADA"
            else:
                color = "⚪"
                category = "Baixa suspeita"
            
            lines.append(f"{color} {emoji} {disease_data['name']}: {prob*100:.0f}%")
            lines.append(f"   {category}\n")
        
        # Focar na doença mais provável
        most_likely = results['most_likely']
        most_likely_data = results['diseases'][most_likely]
        
        lines.append(f"\n💡 FOCO DIAGNÓSTICO: {most_likely_data['name']}\n")
        
        # Análise diagnóstica da doença mais provável
        lines.append("📊 REGRAS ATIVAS")
        for rule_id in most_likely_data['active_rules']:
            lines.append(f"✅ {rule_id}")
        
        # Recomendações da doença mais provável
        recs = self.motores_recomendacao[most_likely].obter_recomendacoes(
            active_rules=most_likely_data['active_rules'],
            collected_data=self.gerenciador_sessao.obter_dados_coletados(session_id),
            probability=most_likely_data['probability']
        )
        
        recs_text = self.motores_recomendacao[most_likely].formatar_recomendacoes(recs)
        lines.append(f"\n{recs_text}")
        
        # Sugestão de exames diferenciais se necessário
        if len(sorted_diseases) >= 2:
            prob_diff = sorted_diseases[0][1] - sorted_diseases[1][1]
            if prob_diff < 0.20:  # Diferença < 20%
                differential_suggestion = self._suggest_differential_exams(sorted_diseases[:2])
                if differential_suggestion:
                    lines.append(f"\n⚖️ DIAGNÓSTICO DIFERENCIAL")
                    lines.append(differential_suggestion)
        
        return "\n".join(lines)
    
    def _suggest_differential_exams(self, top_2_diseases: List[Tuple[str, float]]) -> str:
        """
        Sugere exames que ajudam a diferenciar entre as 2 doenças mais prováveis
        
        Args:
            top_2_diseases: Lista [(disease_id, probability)] das 2 mais prováveis
        
        Returns:
            Texto com sugestão de exame diferencial
        """
        disease1_id, prob1 = top_2_diseases[0]
        disease2_id, prob2 = top_2_diseases[1]
        
        disease1_name = SISTEMA_MULTI_DOENCAS[disease1_id]['name']
        disease2_name = SISTEMA_MULTI_DOENCAS[disease2_id]['name']
        
        suggestions = {
            ('tuberculose', 'pneumonia'): (
                f"📌 {disease1_name} ({prob1*100:.0f}%) vs {disease2_name} ({prob2*100:.0f}%)\n"
                "Solicitar:\n"
                "• Baciloscopia (BAAR) - específica para TB\n"
                "• Cultura de escarro - identifica agente\n"
                "• PCR/Procalcitonina - elevados favorecem Pneumonia aguda"
            ),
            ('pneumonia', 'tuberculose'): (
                f"📌 {disease1_name} ({prob1*100:.0f}%) vs {disease2_name} ({prob2*100:.0f}%)\n"
                "Solicitar:\n"
                "• Baciloscopia (BAAR) - específica para TB\n"
                "• Cultura de escarro - identifica agente\n"
                "• PCR/Procalcitonina - elevados favorecem Pneumonia aguda"
            ),
            ('pneumonia', 'asma'): (
                f"📌 {disease1_name} ({prob1*100:.0f}%) vs {disease2_name} ({prob2*100:.0f}%)\n"
                "Solicitar:\n"
                "• Espirometria com broncodilatador - reversibilidade sugere Asma\n"
                "• Raio-X: infiltrado favorece Pneumonia, normal favorece Asma\n"
                "• Leucograma: leucocitose favorece Pneumonia"
            ),
            ('asma', 'pneumonia'): (
                f"📌 {disease1_name} ({prob1*100:.0f}%) vs {disease2_name} ({prob2*100:.0f}%)\n"
                "Solicitar:\n"
                "• Espirometria com broncodilatador - reversibilidade sugere Asma\n"
                "• Raio-X: infiltrado favorece Pneumonia, normal favorece Asma\n"
                "• Leucograma: leucocitose favorece Pneumonia"
            ),
            ('tuberculose', 'asma'): (
                f"📌 {disease1_name} ({prob1*100:.0f}%) vs {disease2_name} ({prob2*100:.0f}%)\n"
                "Solicitar:\n"
                "• Baciloscopia (BAAR) - específica para TB\n"
                "• Espirometria - reversibilidade sugere Asma\n"
                "• Raio-X: cavitação favorece TB, normal favorece Asma"
            ),
            ('asma', 'tuberculose'): (
                f"📌 {disease1_name} ({prob1*100:.0f}%) vs {disease2_name} ({prob2*100:.0f}%)\n"
                "Solicitar:\n"
                "• Baciloscopia (BAAR) - específica para TB\n"
                "• Espirometria - reversibilidade sugere Asma\n"
                "• Raio-X: cavitação favorece TB, normal favorece Asma"
            )
        }
        
        return suggestions.get((disease1_id, disease2_id), "")
    
    def _ask_clarification(self, ambiguity_type: str, session_id: int) -> str:
        """
        Pergunta clarificação quando sintoma é ambíguo
        
        Args:
            ambiguity_type: Tipo de ambiguidade ('tosse_type', 'febre_intensity', etc)
            session_id: ID da sessão
        
        Returns:
            Pergunta formatada para WhatsApp
        """
        if ambiguity_type == 'tosse_type':
            return (
                "🤔 CLARIFICAÇÃO NECESSÁRIA\n\n"
                "Como é a tosse do paciente?\n\n"
                "1️⃣ Seca (sem catarro)\n"
                "2️⃣ Produtiva (com catarro)\n"
                "3️⃣ Crônica (há mais de 3 semanas)\n\n"
                "Responda com o número."
            )
        elif ambiguity_type == 'febre_intensity':
            return (
                "🤔 CLARIFICAÇÃO NECESSÁRIA\n\n"
                "Qual a intensidade da febre?\n\n"
                "1️⃣ Baixa (até 37.8°C)\n"
                "2️⃣ Moderada (38-39°C)\n"
                "3️⃣ Alta (>39°C)\n\n"
                "Responda com o número."
            )
        elif ambiguity_type == 'duration':
            return (
                "🤔 CLARIFICAÇÃO NECESSÁRIA\n\n"
                "Há quanto tempo os sintomas estão presentes?\n\n"
                "1️⃣ Menos de 1 semana (agudo)\n"
                "2️⃣ 1-3 semanas (subagudo)\n"
                "3️⃣ Mais de 3 semanas (crônico)\n\n"
                "Responda com o número."
            )
        
        return "Por favor, forneça mais informações sobre os sintomas."
    
    def _process_clarification_response(self, session_id: int, response: str, ambiguity_type: str) -> Dict:
        """
        Processa resposta de clarificação
        
        Args:
            session_id: ID da sessão
            response: Resposta do usuário ("1", "2", "3")
            ambiguity_type: Tipo de ambiguidade
        
        Returns:
            Entities atualizadas
        """
        entities = {'symptoms': {}, 'exams': {}}
        
        if ambiguity_type == 'tosse_type':
            if '1' in response:
                entities['symptoms']['tosse_seca'] = 'presente'
            elif '2' in response:
                entities['symptoms']['tosse_produtiva'] = 'presente'
            elif '3' in response:
                entities['symptoms']['tosse_cronica'] = 'presente'
        
        elif ambiguity_type == 'febre_intensity':
            if '1' in response:
                entities['symptoms']['febre'] = 'baixa'
            elif '2' in response:
                entities['symptoms']['febre'] = 'moderada'
            elif '3' in response:
                entities['symptoms']['febre_alta'] = 'alta'
        
        # Salvar entidades clarificadas
        for symptom_id, value in entities['symptoms'].items():
            self.gerenciador_sessao.adicionar_sintoma(session_id, symptom_id, value)
        
        return entities
    
    def _get_multi_disease_rules_info(self) -> str:
        """
        Retorna informações sobre regras de todas as doenças
        
        Returns:
            Texto formatado com regras diagnósticas
        """
        lines = ["📚 REGRAS DIAGNÓSTICAS - SISTEMA MULTI-DOENÇAS\n"]
        
        # TB Rules
        lines.append("🦠 TUBERCULOSE PULMONAR")
        lines.append("R1 (30%): 4 sintomas clínicos")
        lines.append("  • Tosse crônica (>3 sem)")
        lines.append("  • Febre vespertina")
        lines.append("  • Perda de peso")
        lines.append("  • Sudorese noturna")
        lines.append("")
        lines.append("R2 (40%): Raio-X suspeito")
        lines.append("  • Infiltrado ou cavitação")
        lines.append("")
        lines.append("R3 (40%): IGRA/PPD positivo")
        lines.append("R4 (40%): Epidemiologia + história")
        lines.append("R5 (80%): Baciloscopia/Cultura +")
        lines.append("")
        lines.append("Combinações: R1+R2=70%, R1+R5=95%")
        lines.append("")
        
        # Pneumonia Rules
        lines.append("🫁 PNEUMONIA PULMONAR")
        lines.append("R1 (30%): Quadro clínico agudo")
        lines.append("  • Febre alta")
        lines.append("  • Tosse produtiva")
        lines.append("  • Dor torácica")
        lines.append("  • Dispneia")
        lines.append("  • Mal-estar")
        lines.append("")
        lines.append("R2 (40%): Raio-X alterado")
        lines.append("  • Consolidação/infiltrado")
        lines.append("")
        lines.append("R3 (40%): Hemograma alterado")
        lines.append("  • Leucocitose + desvio")
        lines.append("")
        lines.append("R4 (40%): Marcadores elevados")
        lines.append("  • PCR/Procalcitonina")
        lines.append("")
        lines.append("R5 (80%): Cultura positiva")
        lines.append("")
        
        # Asma Rules
        lines.append("🌬️ ASMA PULMONAR")
        lines.append("R1 (30%): Sintomas recorrentes")
        lines.append("  • Chiado no peito")
        lines.append("  • Tosse seca")
        lines.append("  • Dispneia recorrente")
        lines.append("  • Desencadeantes")
        lines.append("")
        lines.append("R2 (40%): Espirometria")
        lines.append("  • VEF1 baixo + reversibilidade ≥12%")
        lines.append("")
        lines.append("R3 (40%): Broncoprovocação +")
        lines.append("R4 (40%): FeNO elevado (>35 ppb)")
        lines.append("R5 (80%): Resposta terapêutica")
        lines.append("  • Melhora com broncodilatador/corticoide")
        
        result = "\n".join(lines)
        
        # Truncar se muito longo
        if len(result) > 1500:
            return result[:1450] + "\n\n...(use /debug para ver completo)"
        
        return result
