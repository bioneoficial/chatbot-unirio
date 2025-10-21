"""
Recommendation Engine - Sistema de Recomendações Médicas
Sugere próximos exames e condutas baseado nas regras ativas
"""

import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class Recommendation:
    """Representa uma recomendação médica"""
    
    def __init__(self, priority: str, category: str, description: str, 
                 reason: str, urgency: str = ""):
        self.priority = priority  # URGENTE, ALTA, COMPLEMENTAR, CONDUTA
        self.category = category  # EXAME, CONDUTA, NOTIFICACAO
        self.description = description
        self.reason = reason
        self.urgency = urgency
    
    def to_dict(self) -> Dict:
        return {
            'priority': self.priority,
            'category': self.category,
            'description': self.description,
            'reason': self.reason,
            'urgency': self.urgency
        }


class RecommendationEngine:
    """Gera recomendações baseadas no estado do diagnóstico"""
    
    def get_recommendations(self, active_rules: List[str], 
                           collected_data: Dict, 
                           probability: float) -> List[Recommendation]:
        """
        Gera recomendações baseadas nas regras ativas e probabilidade
        
        Args:
            active_rules: Lista de IDs de regras ativas
            collected_data: Dados coletados (sintomas e exames)
            probability: Probabilidade atual do diagnóstico
        
        Returns:
            Lista de recomendações ordenadas por prioridade
        """
        recommendations = []
        
        # Diagnóstico confirmado (>=95%)
        if probability >= 0.95:
            recommendations.extend(self._recommendations_confirmed())
        
        # Alta suspeita (70-94%)
        elif probability >= 0.70:
            recommendations.extend(self._recommendations_high_suspicion(active_rules, collected_data))
        
        # Suspeita moderada (40-69%)
        elif probability >= 0.40:
            recommendations.extend(self._recommendations_moderate_suspicion(active_rules, collected_data))
        
        # Suspeita inicial (30-39%)
        elif probability >= 0.30:
            recommendations.extend(self._recommendations_initial_suspicion(active_rules, collected_data))
        
        # Sem regras ativas
        else:
            recommendations.extend(self._recommendations_no_rules(collected_data))
        
        return recommendations
    
    def _recommendations_confirmed(self) -> List[Recommendation]:
        """Recomendações para diagnóstico confirmado (95%)"""
        return [
            Recommendation(
                priority="CONDUTA",
                category="TRATAMENTO",
                description="Iniciar esquema RHZE",
                reason="Diagnóstico de TB Pulmonar confirmado (95%)",
                urgency="Imediato"
            ),
            Recommendation(
                priority="CONDUTA",
                category="NOTIFICACAO",
                description="Notificar vigilância epidemiológica",
                reason="Caso de TB confirmado - notificação compulsória",
                urgency="Até 24 horas"
            ),
            Recommendation(
                priority="CONDUTA",
                category="INVESTIGACAO",
                description="Investigar e avaliar contatos",
                reason="Prevenir transmissão e identificar casos secundários",
                urgency="Nas próximas 2 semanas"
            ),
            Recommendation(
                priority="ALTA",
                category="EXAME",
                description="Solicitar cultura com teste de sensibilidade",
                reason="Identificar resistência a medicamentos",
                urgency="Se ainda não realizado"
            )
        ]
    
    def _recommendations_high_suspicion(self, active_rules: List[str], 
                                       collected_data: Dict) -> List[Recommendation]:
        """Recomendações para alta suspeita (70%)"""
        recs = []
        exams = collected_data.get('exams', {})
        
        # Se não tem R5 (confirmatório), é URGENTE
        if 'R5' not in active_rules:
            if 'baciloscopia' not in exams and 'cultura_escarro' not in exams:
                recs.append(Recommendation(
                    priority="URGENTE",
                    category="EXAME",
                    description="Baciloscopia de escarro (3 amostras)",
                    reason="Confirmar diagnóstico → pode elevar para 95%",
                    urgency="Realizar imediatamente"
                ))
                recs.append(Recommendation(
                    priority="URGENTE",
                    category="EXAME",
                    description="Cultura de escarro para BK",
                    reason="Confirmar diagnóstico e avaliar sensibilidade",
                    urgency="Realizar imediatamente"
                ))
        
        # Complementar com testes imunológicos se ainda não feitos
        if 'R3' not in active_rules and 'igra' not in exams:
            recs.append(Recommendation(
                priority="COMPLEMENTAR",
                category="EXAME",
                description="IGRA (Quantiferon)",
                reason="Reforçar diagnóstico de infecção por TB",
                urgency="Quando possível"
            ))
        
        if 'R4' not in active_rules and 'ppd' not in exams:
            recs.append(Recommendation(
                priority="COMPLEMENTAR",
                category="EXAME",
                description="PPD (Prova Tuberculínica)",
                reason="Alternativa ao IGRA para avaliar infecção",
                urgency="Quando possível"
            ))
        
        return recs
    
    def _recommendations_moderate_suspicion(self, active_rules: List[str], 
                                           collected_data: Dict) -> List[Recommendation]:
        """Recomendações para suspeita moderada (40-69%)"""
        recs = []
        symptoms = collected_data.get('symptoms', {})
        exams = collected_data.get('exams', {})
        
        # Se tem sintomas mas faltam exames de imagem
        if 'R1' in active_rules and 'R2' not in active_rules:
            if 'raio_x_torax' not in exams:
                recs.append(Recommendation(
                    priority="ALTA",
                    category="EXAME",
                    description="Raio-X de tórax (PA e perfil)",
                    reason="Ativar REGRA 2 → probabilidade sobe para 70%",
                    urgency="Realizar em 48-72h"
                ))
            
            if 'tomografia_torax' not in exams:
                recs.append(Recommendation(
                    priority="COMPLEMENTAR",
                    category="EXAME",
                    description="Tomografia de tórax",
                    reason="Avaliar melhor achados pulmonares",
                    urgency="Se Raio-X inconclusivo"
                ))
        
        # Sempre recomendar confirmatório se não foi feito
        if 'baciloscopia' not in exams:
            recs.append(Recommendation(
                priority="ALTA",
                category="EXAME",
                description="Baciloscopia de escarro",
                reason="Buscar confirmação diagnóstica",
                urgency="Realizar em 1 semana"
            ))
        
        return recs
    
    def _recommendations_initial_suspicion(self, active_rules: List[str], 
                                          collected_data: Dict) -> List[Recommendation]:
        """Recomendações para suspeita inicial (30%)"""
        recs = []
        exams = collected_data.get('exams', {})
        
        # Completar investigação com exames de imagem
        if 'raio_x_torax' not in exams:
            recs.append(Recommendation(
                priority="ALTA",
                category="EXAME",
                description="Raio-X de tórax",
                reason="Investigar causa dos sintomas respiratórios",
                urgency="Realizar em 1 semana"
            ))
        
        recs.append(Recommendation(
            priority="COMPLEMENTAR",
            category="CONDUTA",
            description="Monitorar evolução dos sintomas",
            reason="Avaliar progressão do quadro clínico",
            urgency="Retorno em 1-2 semanas"
        ))
        
        return recs
    
    def _recommendations_no_rules(self, collected_data: Dict) -> List[Recommendation]:
        """Recomendações quando nenhuma regra está ativa"""
        return [
            Recommendation(
                priority="COMPLEMENTAR",
                category="CONDUTA",
                description="Coletar história clínica completa",
                reason="Identificar sintomas e fatores de risco",
                urgency=""
            ),
            Recommendation(
                priority="COMPLEMENTAR",
                category="EXAME",
                description="Exames complementares conforme quadro clínico",
                reason="Investigar causas alternativas",
                urgency=""
            )
        ]
    
    def format_recommendations(self, recommendations: List[Recommendation]) -> str:
        """
        Formata recomendações para exibição no WhatsApp
        """
        if not recommendations:
            return "Nenhuma recomendação específica no momento."
        
        lines = ["⚕️ RECOMENDAÇÕES\n"]
        
        # Agrupar por prioridade
        urgent = [r for r in recommendations if r.priority == "URGENTE"]
        high = [r for r in recommendations if r.priority == "ALTA"]
        conduct = [r for r in recommendations if r.priority == "CONDUTA"]
        comp = [r for r in recommendations if r.priority == "COMPLEMENTAR"]
        
        if urgent:
            lines.append("🔴 URGENTE")
            for rec in urgent:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if conduct:
            lines.append("🟣 CONDUTA")
            for rec in conduct:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if high:
            lines.append("🟠 ALTA PRIORIDADE")
            for rec in high:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if comp:
            lines.append("🟡 COMPLEMENTAR")
            for rec in comp:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        return "\n".join(lines)


# ==================== PNEUMONIA RECOMMENDATION ENGINE ====================

class PneumoniaRecommendationEngine:
    """
    Sistema de recomendações para Pneumonia Pulmonar
    Sugere antibióticos, exames e critérios de internação
    """
    
    def get_recommendations(self, active_rules: List[str], 
                           collected_data: Dict, 
                           probability: float) -> List[Recommendation]:
        """
        Gera recomendações baseadas em probabilidade de Pneumonia
        
        Args:
            active_rules: Lista de regras ativas (['R1', 'R2', etc])
            collected_data: Dict com symptoms e exams
            probability: 0.0-1.0
        
        Returns:
            Lista de Recommendation ordenadas por prioridade
        """
        recommendations = []
        
        # Análise de completude dos dados
        has_symptoms = 'R1' in active_rules
        has_image = 'R2' in active_rules
        has_hemograma = 'R3' in active_rules
        has_inflammatory = 'R4' in active_rules
        has_confirmatory = 'R5' in active_rules
        
        # Exames faltantes
        missing_exams = self._identify_missing_exams(active_rules, collected_data)
        
        # Recomendações baseadas em probabilidade
        if probability >= 0.95:
            # PNEUMONIA CONFIRMADA
            recommendations.extend(self._recommendations_confirmed())
            
        elif probability >= 0.70:
            # ALTA SUSPEITA
            recommendations.extend(self._recommendations_high_suspicion(missing_exams))
            
        elif probability >= 0.30:
            # SUSPEITA MODERADA
            recommendations.extend(self._recommendations_moderate_suspicion(missing_exams))
            
        else:
            # BAIXA SUSPEITA
            recommendations.extend(self._recommendations_low_suspicion())
        
        # Critérios de gravidade
        severity_recs = self._check_severity_criteria(collected_data)
        recommendations.extend(severity_recs)
        
        return recommendations
    
    def _identify_missing_exams(self, active_rules: List[str], 
                                 collected_data: Dict) -> List[str]:
        """Identifica quais exames ainda não foram realizados"""
        missing = []
        exams = collected_data.get('exams', {})
        
        if 'R2' not in active_rules and 'raio_x_torax' not in exams:
            missing.append('raio_x_torax')
        
        if 'R3' not in active_rules and 'hemograma' not in exams:
            missing.append('hemograma')
        
        if 'R4' not in active_rules:
            if 'pcr' not in exams:
                missing.append('pcr')
            if 'procalcitonina' not in exams:
                missing.append('procalcitonina')
        
        if 'R5' not in active_rules and 'cultura_escarro' not in exams:
            missing.append('cultura_escarro')
        
        return missing
    
    def _recommendations_confirmed(self) -> List[Recommendation]:
        """Recomendações para pneumonia confirmada (95%)"""
        return [
            Recommendation(
                priority="URGENTE",
                category="CONDUTA",
                description="Iniciar antibioticoterapia imediatamente",
                reason="Pneumonia bacteriana confirmada (95%)",
                urgency="Imediato"
            ),
            Recommendation(
                priority="URGENTE",
                category="CONDUTA",
                description="Esquema empírico: Amoxicilina 1g 8/8h VO (ambulatorial) ou Ceftriaxone 1-2g IV (internado)",
                reason="Cobertura para S. pneumoniae e outros patógenos comuns",
                urgency="Início imediato"
            ),
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Avaliar critérios de internação (CURB-65, PSI)",
                reason="Determinar se tratamento ambulatorial ou hospitalar",
                urgency="Nas primeiras 4 horas"
            ),
            Recommendation(
                priority="ALTA",
                category="EXAME",
                description="Gasometria arterial se SpO2 <92%",
                reason="Avaliar insuficiência respiratória",
                urgency="Se sinais de gravidade"
            ),
            Recommendation(
                priority="COMPLEMENTAR",
                category="EXAME",
                description="Hemocultura (2 amostras) antes do antibiótico",
                reason="Identificar agente etiológico e resistências",
                urgency="Se possível coletar antes da primeira dose"
            )
        ]
    
    def _recommendations_high_suspicion(self, missing_exams: List[str]) -> List[Recommendation]:
        """Recomendações para alta suspeita (70%)"""
        recs = [
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Considerar início de antibioticoterapia empírica",
                reason="Alta suspeita clínica de pneumonia (70%)",
                urgency="Idealmente nas primeiras 4-8 horas"
            ),
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Amoxicilina-clavulanato 875/125mg 12/12h VO ou Ceftriaxone 1g IV",
                reason="Cobertura empírica para pneumonia comunitária",
                urgency="Após coleta de exames"
            )
        ]
        
        # Exames faltantes
        if 'cultura_escarro' in missing_exams:
            recs.append(Recommendation(
                priority="ALTA",
                category="EXAME",
                description="Cultura de escarro",
                reason="Confirmar diagnóstico e identificar agente",
                urgency="Antes do antibiótico se possível"
            ))
        
        if 'hemograma' in missing_exams:
            recs.append(Recommendation(
                priority="ALTA",
                category="EXAME",
                description="Hemograma completo",
                reason="Avaliar leucocitose e desvio à esquerda",
                urgency="Urgente"
            ))
        
        if 'pcr' in missing_exams or 'procalcitonina' in missing_exams:
            recs.append(Recommendation(
                priority="COMPLEMENTAR",
                category="EXAME",
                description="PCR e/ou Procalcitonina",
                reason="Marcadores inflamatórios reforçam diagnóstico",
                urgency="Quando disponível"
            ))
        
        return recs
    
    def _recommendations_moderate_suspicion(self, missing_exams: List[str]) -> List[Recommendation]:
        """Recomendações para suspeita moderada (30%)"""
        recs = []
        
        # Priorizar exames complementares
        if 'raio_x_torax' in missing_exams:
            recs.append(Recommendation(
                priority="URGENTE",
                category="EXAME",
                description="Raio-X de tórax PA e perfil",
                reason="Essencial para confirmar pneumonia",
                urgency="Prioritário"
            ))
        
        if 'hemograma' in missing_exams:
            recs.append(Recommendation(
                priority="ALTA",
                category="EXAME",
                description="Hemograma completo",
                reason="Avaliar resposta inflamatória",
                urgency="Nas próximas 24h"
            ))
        
        recs.append(Recommendation(
            priority="ALTA",
            category="CONDUTA",
            description="Reavaliar em 24-48h",
            reason="Observar evolução clínica antes de iniciar antibiótico",
            urgency="Retorno programado"
        ))
        
        return recs
    
    def _recommendations_low_suspicion(self) -> List[Recommendation]:
        """Recomendações para baixa suspeita (<30%)"""
        return [
            Recommendation(
                priority="COMPLEMENTAR",
                category="CONDUTA",
                description="Investigar outras causas de sintomas respiratórios",
                reason="Baixa probabilidade de pneumonia bacteriana",
                urgency="Avaliação clínica"
            ),
            Recommendation(
                priority="COMPLEMENTAR",
                category="EXAME",
                description="Raio-X de tórax se sintomas persistirem",
                reason="Descartar outras patologias pulmonares",
                urgency="Se sintomas >7 dias"
            )
        ]
    
    def _check_severity_criteria(self, collected_data: Dict) -> List[Recommendation]:
        """Verifica critérios de gravidade e gera alertas"""
        recs = []
        symptoms = collected_data.get('symptoms', {})
        
        # Sinais de gravidade
        if 'dispneia' in symptoms:
            recs.append(Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="⚠️ Dispneia presente: Avaliar oximetria/gasometria",
                reason="Sinal de possível insuficiência respiratória",
                urgency="Imediato"
            ))
        
        # Sugestão de score CURB-65
        recs.append(Recommendation(
            priority="COMPLEMENTAR",
            category="CONDUTA",
            description="Calcular CURB-65 para estratificação de risco",
            reason="Auxilia decisão de local de tratamento (ambulatorial vs internação)",
            urgency="Durante avaliação"
        ))
        
        return recs
    
    def format_recommendations(self, recommendations: List[Recommendation]) -> str:
        """Formata recomendações para WhatsApp"""
        if not recommendations:
            return "Nenhuma recomendação adicional no momento."
        
        # Agrupar por prioridade
        urgent = [r for r in recommendations if r.priority == "URGENTE"]
        high = [r for r in recommendations if r.priority == "ALTA"]
        conduct = [r for r in recommendations if r.priority == "CONDUTA"]
        comp = [r for r in recommendations if r.priority == "COMPLEMENTAR"]
        
        lines = ["⚕️ RECOMENDAÇÕES\n"]
        
        if urgent:
            lines.append("🔴 URGENTE")
            for rec in urgent:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if conduct:
            lines.append("🟣 CONDUTA")
            for rec in conduct:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if high:
            lines.append("🟠 ALTA PRIORIDADE")
            for rec in high:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if comp:
            lines.append("🟡 COMPLEMENTAR")
            for rec in comp:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        return "\n".join(lines)


# ==================== ASMA RECOMMENDATION ENGINE ====================

class AsmaRecommendationEngine:
    """
    Sistema de recomendações para Asma Pulmonar
    Segue diretrizes GINA (Global Initiative for Asthma)
    """
    
    def get_recommendations(self, active_rules: List[str], 
                           collected_data: Dict, 
                           probability: float) -> List[Recommendation]:
        """
        Gera recomendações baseadas em probabilidade de Asma
        
        Args:
            active_rules: Lista de regras ativas (['R1', 'R2', etc])
            collected_data: Dict com symptoms e exams
            probability: 0.0-1.0
        
        Returns:
            Lista de Recommendation ordenadas por prioridade
        """
        recommendations = []
        
        # Análise de completude
        has_symptoms = 'R1' in active_rules
        has_spirometry = 'R2' in active_rules
        has_bronchoprovocation = 'R3' in active_rules
        has_feno = 'R4' in active_rules
        has_therapeutic_response = 'R5' in active_rules
        
        # Exames faltantes
        missing_exams = self._identify_missing_exams(active_rules, collected_data)
        
        # Recomendações baseadas em probabilidade
        if probability >= 0.95:
            # ASMA CONFIRMADA
            recommendations.extend(self._recommendations_confirmed())
            
        elif probability >= 0.70:
            # ALTA SUSPEITA
            recommendations.extend(self._recommendations_high_suspicion(missing_exams))
            
        elif probability >= 0.30:
            # SUSPEITA MODERADA
            recommendations.extend(self._recommendations_moderate_suspicion(missing_exams))
            
        else:
            # BAIXA SUSPEITA
            recommendations.extend(self._recommendations_low_suspicion())
        
        # Educação sobre desencadeantes
        if has_symptoms:
            recommendations.extend(self._trigger_education())
        
        return recommendations
    
    def _identify_missing_exams(self, active_rules: List[str], 
                                 collected_data: Dict) -> List[str]:
        """Identifica exames ainda não realizados"""
        missing = []
        exams = collected_data.get('exams', {})
        
        if 'R2' not in active_rules and 'espirometria' not in exams:
            missing.append('espirometria')
        
        if 'R3' not in active_rules and 'broncoprovocacao' not in exams:
            missing.append('broncoprovocacao')
        
        if 'R4' not in active_rules and 'feno' not in exams:
            missing.append('feno')
        
        if 'R5' not in active_rules and 'resposta_terapeutica' not in exams:
            missing.append('resposta_terapeutica')
        
        return missing
    
    def _recommendations_confirmed(self) -> List[Recommendation]:
        """Recomendações para asma confirmada (95%)"""
        return [
            Recommendation(
                priority="URGENTE",
                category="CONDUTA",
                description="Iniciar tratamento controlador imediatamente",
                reason="Asma confirmada (95%) requer controle inflamatório",
                urgency="Imediato"
            ),
            Recommendation(
                priority="URGENTE",
                category="CONDUTA",
                description="Corticoide inalatório em dose baixa: Budesonida 200mcg 12/12h ou Fluticasona 125mcg 12/12h",
                reason="Tratamento de manutenção para controle da inflamação brônquica",
                urgency="Iniciar hoje"
            ),
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Broncodilatador de resgate: Salbutamol spray (2 puffs PRN)",
                reason="Para alívio de sintomas agudos",
                urgency="Prescrever junto com controlador"
            ),
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Classificar gravidade da asma (GINA Steps 1-5)",
                reason="Determinar intensidade do tratamento necessário",
                urgency="Durante consulta"
            ),
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Educação: técnica inalatória, identificação de desencadeantes, plano de ação",
                reason="Fundamental para adesão e controle adequado",
                urgency="Primeira consulta"
            ),
            Recommendation(
                priority="COMPLEMENTAR",
                category="CONDUTA",
                description="Agendar retorno em 1-3 meses para avaliar controle",
                reason="Monitorar resposta terapêutica e ajustar tratamento",
                urgency="Agendar antes de sair"
            )
        ]
    
    def _recommendations_high_suspicion(self, missing_exams: List[str]) -> List[Recommendation]:
        """Recomendações para alta suspeita (70%)"""
        recs = [
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Considerar trial terapêutico com corticoide inalatório + broncodilatador",
                reason="Alta suspeita clínica de asma (70%)",
                urgency="Iniciar enquanto aguarda exames"
            ),
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Budesonida 200mcg 12/12h + Salbutamol PRN por 4 semanas",
                reason="Trial diagnóstico-terapêutico",
                urgency="Trial de 1 mês"
            )
        ]
        
        # Exames confirmatórios faltantes
        if 'espirometria' in missing_exams:
            recs.append(Recommendation(
                priority="URGENTE",
                category="EXAME",
                description="Espirometria com prova broncodilatadora",
                reason="Essencial para confirmar asma e documentar reversibilidade",
                urgency="Agendar com prioridade"
            ))
        
        if 'feno' in missing_exams:
            recs.append(Recommendation(
                priority="COMPLEMENTAR",
                category="EXAME",
                description="FeNO (óxido nítrico exalado)",
                reason="Avalia inflamação eosinofílica das vias aéreas",
                urgency="Se disponível"
            ))
        
        return recs
    
    def _recommendations_moderate_suspicion(self, missing_exams: List[str]) -> List[Recommendation]:
        """Recomendações para suspeita moderada (30%)"""
        recs = []
        
        # Priorizar espirometria
        if 'espirometria' in missing_exams:
            recs.append(Recommendation(
                priority="URGENTE",
                category="EXAME",
                description="Espirometria com prova broncodilatadora",
                reason="Exame fundamental para diagnóstico de asma",
                urgency="Prioritário"
            ))
        
        recs.extend([
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Orientar uso de broncodilatador de resgate PRN",
                reason="Alívio sintomático enquanto investiga",
                urgency="Prescrever se sintomas limitantes"
            ),
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="Identificar e orientar evitar desencadeantes",
                reason="Medidas não-farmacológicas importantes",
                urgency="Orientação na consulta"
            ),
            Recommendation(
                priority="COMPLEMENTAR",
                category="CONDUTA",
                description="Reavaliar em 2-4 semanas com resultado da espirometria",
                reason="Definir diagnóstico e conduta",
                urgency="Retorno programado"
            )
        ])
        
        return recs
    
    def _recommendations_low_suspicion(self) -> List[Recommendation]:
        """Recomendações para baixa suspeita (<30%)"""
        return [
            Recommendation(
                priority="COMPLEMENTAR",
                category="CONDUTA",
                description="Investigar outras causas de sintomas respiratórios",
                reason="Baixa probabilidade de asma",
                urgency="Avaliação clínica"
            ),
            Recommendation(
                priority="COMPLEMENTAR",
                category="EXAME",
                description="Espirometria se sintomas persistirem ou piorarem",
                reason="Não descartar completamente asma",
                urgency="Se sintomas recorrentes"
            )
        ]
    
    def _trigger_education(self) -> List[Recommendation]:
        """Educação sobre desencadeantes identificados"""
        return [
            Recommendation(
                priority="ALTA",
                category="CONDUTA",
                description="📚 EDUCAÇÃO: Controle ambiental",
                reason="Evitar desencadeantes é fundamental no controle da asma",
                urgency="Orientar na consulta"
            ),
            Recommendation(
                priority="COMPLEMENTAR",
                category="CONDUTA",
                description="Orientações: evitar poeira/ácaros (capas anti-alérgicas), fumaça, perfumes fortes, exercícios em ar frio",
                reason="Redução de exposição diminui frequência de crises",
                urgency="Fornecer material educativo"
            ),
            Recommendation(
                priority="COMPLEMENTAR",
                category="CONDUTA",
                description="Plano de Ação Escrito: quando usar resgate, quando procurar emergência",
                reason="Empoderamento do paciente para manejo adequado",
                urgency="Entregar na consulta"
            )
        ]
    
    def format_recommendations(self, recommendations: List[Recommendation]) -> str:
        """Formata recomendações para WhatsApp"""
        if not recommendations:
            return "Nenhuma recomendação adicional no momento."
        
        # Agrupar por prioridade
        urgent = [r for r in recommendations if r.priority == "URGENTE"]
        high = [r for r in recommendations if r.priority == "ALTA"]
        conduct = [r for r in recommendations if r.priority == "CONDUTA"]
        comp = [r for r in recommendations if r.priority == "COMPLEMENTAR"]
        
        lines = ["⚕️ RECOMENDAÇÕES - ASMA\n"]
        
        if urgent:
            lines.append("🔴 URGENTE")
            for rec in urgent:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if conduct:
            lines.append("🟣 CONDUTA")
            for rec in conduct:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if high:
            lines.append("🟠 ALTA PRIORIDADE")
            for rec in high:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if comp:
            lines.append("🟡 COMPLEMENTAR")
            for rec in comp:
                lines.append(f"• {rec.description}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        return "\n".join(lines)
