"""
WhatsApp Interface - Formatação de Mensagens
Formata mensagens com emojis e estrutura clara para WhatsApp
"""

import logging
from typing import List, Dict, Optional
from ontologia import EstadoSessao

logger = logging.getLogger(__name__)


class FormatadorWhatsApp:
    """Formata mensagens para interface do WhatsApp"""
    
    def formatar_saudacao(self) -> str:
        """Mensagem de boas-vindas"""
        return (
            "Olá, Dr(a)! 👨‍⚕️\n\n"
            "Sou seu assistente para diagnóstico de Doença Pulmonar.\n\n"
            "Como posso ajudar?\n"
            "• Digite NOVO para avaliar um paciente\n"
            "• Digite AJUDA para ver comandos\n"
            "• Digite REGRAS para ver critérios diagnósticos"
        )
    
    def formatar_greeting(self) -> str:
        """Alias para formatar_saudacao - mantido para compatibilidade"""
        return self.formatar_saudacao()
    
    def formatar_prompt_novo_caso(self) -> str:
        """Solicita informações sobre novo caso"""
        return (
            "📋 NOVO CASO\n\n"
            "Vamos iniciar a avaliação.\n\n"
            "Me conte sobre os sintomas do paciente, ou\n"
            "digite o ID do paciente (opcional)."
        )
    
    def formatar_pergunta_sintoma(self, symptom_name: str, is_first: bool = False) -> str:
        """Pergunta sobre um sintoma específico"""
        messages = {
            'tosse_cronica': "O paciente apresenta tosse há mais de 3 semanas?\n\nResponda: Sim, Não, ou informe a duração",
            'febre': "O paciente tem febre diária?",
            'perda_peso': "O paciente apresenta perda de peso não intencional?",
            'sudorese_noturna': "O paciente relata sudorese noturna?"
        }
        
        question = messages.get(symptom_name, f"O paciente apresenta {symptom_name}?")
        
        if is_first:
            return f"🩺 SINTOMAS CLÍNICOS\n\n{question}"
        else:
            return question
    
    def formatar_confirmacao_sintomas(self, symptoms_collected: Dict) -> str:
        """Confirma sintomas coletados"""
        lines = ["✅ Sintomas registrados:\n"]
        
        symptom_names = {
            'tosse_cronica': 'Tosse',
            'febre': 'Febre diária',
            'perda_peso': 'Perda de peso',
            'sudorese_noturna': 'Sudorese noturna'
        }
        
        for symptom_id, value in symptoms_collected.items():
            name = symptom_names.get(symptom_id, symptom_id)
            if 'semanas' in value:
                lines.append(f"• {name}: {value} ✓")
            else:
                lines.append(f"• {name} ✓")
        
        return "\n".join(lines)
    
    def formatar_pergunta_exame_imagem(self) -> str:
        """Pergunta sobre exames de imagem"""
        return (
            "🔬 EXAMES DE IMAGEM\n\n"
            "O paciente realizou Raio-X ou Tomografia de tórax?\n\n"
            "Se sim, descreva os achados ou informe:\n"
            "• Normal\n"
            "• Condensação/infiltrado\n"
            "• Derrame pleural\n"
            "• Cavitação\n\n"
            "Ou responda: Não realizou"
        )
    
    def formatar_pergunta_exame_laboratorio(self) -> str:
        """
        Pergunta sobre exames laboratoriais
        MULTI-DISEASE: Aceita QUALQUER exame das 3 doenças
        """
        return (
            "🧪 EXAMES LABORATORIAIS\n\n"
            "Informe os resultados(positivo/negativo/outro valor) de QUALQUER exame realizado:\n\n"
            "🦠 TB: Baciloscopia, Cultura BK, IGRA, PPD\n"
            "🫁 Pneumonia: Hemograma, PCR, Procalcitonina, Cultura\n"
            "🌬️ Asma: Espirometria, Broncoprovocação, FeNO, IgE\n\n"
            "💡 Exemplos:\n"
            "• 'Baciloscopia positiva +++'\n"
            "• 'Hemograma: leucócitos 18.000'\n"
            "• 'Espirometria VEF1 reduzido com reversibilidade 15%'\n"
            "• 'PPD 15mm'\n"
            "• 'FeNO 45 ppb'\n\n"
            "Ou responda: Não realizou"
        )
    
    def formatar_atualizacao_probabilidade(self, active_rules: List[str], 
                                  probability: float,
                                  explanation: str) -> str:
        """Formata atualização de probabilidade"""
        return explanation
    
    def formatar_resumo_caso(self, session_data: EstadoSessao, active_rules: List[str], 
                           probability: float) -> str:
        """Formata resumo completo do caso"""
        lines = ["📄 RESUMO DO CASO\n"]
        
        # Sintomas
        symptoms = session_data.get('collected_data', {}).get('symptoms', {})
        if symptoms:
            lines.append("🩺 Sintomas:")
            symptom_names = {
                'tosse_cronica': 'Tosse',
                'febre': 'Febre',
                'perda_peso': 'Perda de peso',
                'sudorese_noturna': 'Sudorese noturna'
            }
            for s_id, value in symptoms.items():
                name = symptom_names.get(s_id, s_id)
                lines.append(f"  • {name}: {value}")
            lines.append("")
        
        # Exames
        exams = session_data.get('collected_data', {}).get('exams', {})
        if exams:
            lines.append("🔬 Exames:")
            exam_names = {
                'raio_x_torax': 'Raio-X tórax',
                'tomografia_torax': 'Tomografia',
                'igra': 'IGRA',
                'ppd': 'PPD',
                'baciloscopia': 'Baciloscopia',
                'cultura_escarro': 'Cultura escarro'
            }
            for e_id, result in exams.items():
                name = exam_names.get(e_id, e_id)
                lines.append(f"  • {name}: {result}")
            lines.append("")
        
        # Regras e probabilidade
        if active_rules:
            lines.append(f"📊 Regras ativas: {', '.join(active_rules)}")
            lines.append(f"📈 Probabilidade: {int(probability*100)}%\n")
        
        return "\n".join(lines)
    
    def formatar_confirmacao_salvamento(self, case_id: int, probability: float) -> str:
        """Confirmação de caso salvo"""
        # Proteger contra probability None
        prob_text = f"{int(probability*100)}%" if probability is not None else "N/A"
        
        return (
            f"✅ CASO SALVO COM SUCESSO\n\n"
            f"📋 ID do caso: {case_id}\n"
            f"📊 Probabilidade final: {prob_text}\n"
            f"📅 Data: {self._get_current_date()}\n\n"
            f"Digite NOVO para avaliar outro paciente."
        )
    
    def formatar_menu_ajuda(self) -> str:
        """Menu de ajuda com comandos"""
        return (
            "📱 COMANDOS DISPONÍVEIS\n\n"
            "• NOVO - Iniciar nova avaliação\n"
            "• SALVAR - Salvar e finalizar caso atual\n"
            "• CANCELAR - Cancelar avaliação atual\n"
            "• RESUMO - Ver resumo do caso atual\n"
            "• REGRAS - Ver critérios diagnósticos\n"
            "• AJUDA - Ver este menu\n\n"
            "Você também pode conversar naturalmente\n"
            "descrevendo os sintomas e exames do paciente."
        )
    
    def formatar_help_menu(self) -> str:
        """Alias para formatar_menu_ajuda - mantido para compatibilidade"""
        return self.formatar_menu_ajuda()
    
    def formatar_info_regras(self, rules_text: str) -> str:
        """Formata informações sobre as regras"""
        return rules_text
    
    def formatar_confirmacao_cancelamento(self) -> str:
        """Confirmação de cancelamento"""
        return (
            "❌ Avaliação cancelada.\n\n"
            "Digite NOVO para iniciar outra avaliação."
        )
    
    def formatar_mensagem_erro(self, error_type: str = "generic") -> str:
        """Mensagens de erro"""
        messages = {
            "generic": "Desculpe, ocorreu um erro. Por favor, tente novamente.",
            "no_session": "Nenhuma avaliação em andamento. Digite NOVO para iniciar.",
            "invalid_input": "Não entendi. Por favor, seja mais específico ou digite AJUDA."
        }
        return messages.get(error_type, messages["generic"])
    
    def formatar_mensagem_pensando(self) -> str:
        """Mensagem enquanto processa"""
        return "⏳ Analisando..."
    
    def formatar_prompt_continuacao(self, next_step: str) -> str:
        """Pergunta sobre continuar"""
        prompts = {
            "more_symptoms": "Há outros sintomas que gostaria de informar?",
            "more_exams": "Há outros exames que gostaria de informar?",
            "save_or_continue": "Deseja SALVAR o caso ou CONTINUAR a investigação?"
        }
        return prompts.get(next_step, "Como deseja prosseguir?")
    
    @staticmethod
    def _get_current_date() -> str:
        """Retorna data atual formatada"""
        from datetime import datetime
        return datetime.now().strftime("%d/%m/%Y %H:%M")
    
    def formatar_new_case_prompt(self) -> str:
        """Prompt para novo caso clinico"""
        return (
            "📋 NOVO CASO CLÍNICO\n\n"
            "Vamos iniciar a avaliação do paciente.\n\n"
            "Por favor, informe:\n"
            "• ID do paciente (opcional)\n"
            "• Sintomas principais\n"
            "• Duração dos sintomas\n\n"
            "Exemplo: 'Paciente 123, tosse há 4 semanas, febre diária'\n\n"
            "Ou digite AJUDA para ver comandos disponíveis."
        )
    
    def formatar_error_message(self, error_type: str = "generic") -> str:
        """Mensagens de erro traduzidas"""
        messages = {
            "generic": "❌ Desculpe, ocorreu um erro. Por favor, tente novamente.",
            "no_session": "⚠️ Nenhuma avaliação em andamento. Digite NOVO para iniciar.",
            "invalid_input": "🤔 Não entendi. Por favor, seja mais específico ou digite AJUDA.",
            "invalid_state": "🔄 Estado inválido da sessão. Por favor, digite NOVO para reiniciar."
        }
        return messages.get(error_type, messages["generic"])
    
    def formatar_cancel_confirmation(self) -> str:
        """Confirmação de cancelamento - alias para compatibilidade"""
        return self.formatar_confirmacao_cancelamento()
    
    def formatar_symptom_confirmation(self, symptoms: Dict) -> str:
        """Confirmação de sintomas - alias para compatibilidade"""
        return self.formatar_confirmacao_sintomas(symptoms)
    
    def formatar_lab_exam_question(self) -> str:
        """Pergunta sobre exames laboratoriais - alias para compatibilidade"""
        return self.formatar_pergunta_exame_laboratorio()
    
    def formatar_image_exam_question(self) -> str:
        """Pergunta sobre exames de imagem - alias para compatibilidade"""
        return self.formatar_pergunta_exame_imagem()
    
    def formatar_symptom_question(self, symptom_name: str, is_first: bool = False) -> str:
        """Pergunta sobre sintoma - alias para compatibilidade"""
        return self.formatar_pergunta_sintoma(symptom_name, is_first)
    
    def formatar_case_summary(self, session_data: EstadoSessao, active_rules: List[str], 
                            probability: float) -> str:
        """Resumo do caso - alias para compatibilidade"""
        return self.formatar_resumo_caso(session_data, active_rules, probability)
    
    def formatar_save_confirmation(self, case_id: int, probability: float) -> str:
        """Confirmação de salvamento - alias para compatibilidade"""
        return self.formatar_confirmacao_salvamento(case_id, probability)
    
    def formatar_nao_entendido(self, suggestion: str = "") -> str:
        """Mensagem quando não entende a entrada"""
        msg = "🤔 Desculpe, não entendi completamente.\n\n"
        if suggestion:
            msg += f"💡 {suggestion}\n\n"
        msg += "Digite AJUDA para ver comandos disponíveis."
        return msg
