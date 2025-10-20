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
