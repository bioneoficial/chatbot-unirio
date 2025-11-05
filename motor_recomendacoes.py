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
        self.categoria = category  # EXAME, CONDUTA, NOTIFICACAO
        self.descricao = description
        self.reason = reason
        self.urgency = urgency
    
    def to_dict(self) -> Dict:
        return {
            'priority': self.priority,
            'category': self.categoria,
            'description': self.descricao,
            'reason': self.reason,
            'urgency': self.urgency
        }


class MotorRecomendacoes:
    """Gera recomendações baseadas no estado do diagnóstico"""
    
    def obter_recomendacoes(self, active_rules: List[str], 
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
        recomendacoes = []
        
        # Diagnóstico confirmado (>=95%)
        if probability >= 0.95:
            recomendacoes.extend(self._recomendacoes_confirmado())
        
        # Alta suspeita (70-94%)
        elif probability >= 0.70:
            recomendacoes.extend(self._recomendacoes_alta_suspeita(active_rules, collected_data))
        
        # Suspeita moderada (40-69%)
        elif probability >= 0.40:
            recomendacoes.extend(self._recomendacoes_suspeita_moderada(active_rules, collected_data))
        
        # Suspeita inicial (30-39%)
        elif probability >= 0.30:
            recomendacoes.extend(self._recomendacoes_suspeita_inicial(active_rules, collected_data))
        
        # Sem regras ativas
        else:
            recomendacoes.extend(self._recomendacoes_sem_regras(collected_data))
        
        return recomendacoes
    
    def _recomendacoes_confirmado(self) -> List[Recommendation]:
        """Recomendações para diagnóstico confirmado (95%)"""
        return [
            Recommendation(
                priority="CONDUTA",
                category="TRATAMENTO",
                description="Iniciar esquema RHZE",
                reason="Tratamento da tuberculose pulmonar sensível",
                urgency="Imediato"
            ),
            Recommendation(
                priority="ALTA",
                category="EXAMES",
                description="Coletar amostra para cultura",
                reason="Identificar agente etiológico e resistências",
                urgency="Se possível coletar antes da primeira dose"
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
    
    def _recomendacoes_alta_suspeita(self, active_rules: List[str], 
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
    
    def _recomendacoes_suspeita_moderada(self, active_rules: List[str], 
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
    
    def _recomendacoes_suspeita_inicial(self, active_rules: List[str], 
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
    
    def _recomendacoes_sem_regras(self, collected_data: Dict) -> List[Recommendation]:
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
    
    def formatar_recomendacoes(self, recommendations: List[Recommendation]) -> str:
        """
        Formata recomendações para exibição no WhatsApp
        """
        if not recommendations:
            return "Nenhuma recomendação específica no momento."
        
        lines = ["⚕️ RECOMENDAÇÕES\n"]
        
        # Agrupar por prioridade
        urgentes = [r for r in recommendations if r.priority == "URGENTE"]
        altas = [r for r in recommendations if r.priority == "ALTA"]
        condutas = [r for r in recommendations if r.priority == "CONDUTA"]
        complementares = [r for r in recommendations if r.priority == "COMPLEMENTAR"]
        
        if urgentes:
            lines.append("🔴 URGENTE")
            for rec in urgentes:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if condutas:
            lines.append("🟣 CONDUTA")
            for rec in condutas:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if altas:
            lines.append("🟠 ALTA PRIORIDADE")
            for rec in altas:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if complementares:
            lines.append("🟡 COMPLEMENTAR")
            for rec in complementares:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        return "\n".join(lines)


# ==================== PNEUMONIA RECOMMENDATION ENGINE ====================

class MotorRecomendacoesPneumonia:
    """
    Sistema de recomendações para Pneumonia Pulmonar
    Sugere antibióticos, exames e critérios de internação
    """
    
    def obter_recomendacoes(self, active_rules: List[str], 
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
        recomendacoes = []
        
        # Análise de completude dos dados
        tem_sintomas = 'R1' in active_rules
        tem_imagem = 'R2' in active_rules
        tem_hemograma = 'R3' in active_rules
        tem_inflamatorio = 'R4' in active_rules
        tem_confirmatorio = 'R5' in active_rules
        
        # Exames faltantes
        exames_faltantes = self._identificar_exames_faltantes(active_rules, collected_data)
        
        # Recomendações baseadas em probabilidade
        if probability >= 0.95:
            # PNEUMONIA CONFIRMADA
            recomendacoes.extend(self._recommendations_confirmed())
            
        elif probability >= 0.70:
            # ALTA SUSPEITA
            recomendacoes.extend(self._recommendations_high_suspicion(exames_faltantes))
            
        elif probability >= 0.30:
            # SUSPEITA MODERADA
            recomendacoes.extend(self._recommendations_moderate_suspicion(exames_faltantes))
            
        else:
            # BAIXA SUSPEITA
            recomendacoes.extend(self._recommendations_low_suspicion())
        
        # Critérios de gravidade
        recomendacoes_gravidade = self._check_severity_criteria(collected_data)
        recomendacoes.extend(recomendacoes_gravidade)
        
        return recomendacoes
    
    def _identificar_exames_faltantes(self, active_rules: List[str], 
                                 collected_data: Dict) -> List[str]:
        """Identifica quais exames ainda não foram realizados"""
        faltantes = []
        exams = collected_data.get('exams', {})
        
        if 'R2' not in active_rules and 'raio_x_torax' not in exams:
            faltantes.append('raio_x_torax')
        
        if 'R3' not in active_rules and 'hemograma' not in exams:
            faltantes.append('hemograma')
        
        if 'R4' not in active_rules:
            if 'pcr' not in exams:
                faltantes.append('pcr')
            if 'procalcitonina' not in exams:
                faltantes.append('procalcitonina')
        
        if 'R5' not in active_rules and 'cultura_escarro' not in exams:
            faltantes.append('cultura_escarro')
        
        return faltantes
    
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
    
    def formatar_recomendacoes(self, recommendations: List[Recommendation]) -> str:
        """Formata recomendações para WhatsApp"""
        if not recommendations:
            return "Nenhuma recomendação adicional no momento."
        
        # Agrupar por prioridade
        urgentes = [r for r in recommendations if r.priority == "URGENTE"]
        altas = [r for r in recommendations if r.priority == "ALTA"]
        condutas = [r for r in recommendations if r.priority == "CONDUTA"]
        complementares = [r for r in recommendations if r.priority == "COMPLEMENTAR"]
        
        lines = ["⚕️ RECOMENDAÇÕES\n"]
        
        if urgentes:
            lines.append("🔴 URGENTE")
            for rec in urgentes:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if condutas:
            lines.append("🟣 CONDUTA")
            for rec in condutas:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if altas:
            lines.append("🟠 ALTA PRIORIDADE")
            for rec in altas:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if complementares:
            lines.append("🟡 COMPLEMENTAR")
            for rec in complementares:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        return "\n".join(lines)


# ==================== ASMA RECOMMENDATION ENGINE ====================

class MotorRecomendacoesAsma:
    """
    Sistema de recomendações para Asma Pulmonar
    Segue diretrizes GINA (Global Initiative for Asthma)
    """
    
    def obter_recomendacoes(self, active_rules: List[str], 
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
        recomendacoes = []
        
        # Análise de completude
        tem_sintomas = 'R1' in active_rules
        tem_espirometria = 'R2' in active_rules
        tem_broncoprovocacao = 'R3' in active_rules
        tem_feno = 'R4' in active_rules
        tem_resposta_terapeutica = 'R5' in active_rules
        
        # Exames faltantes
        exames_faltantes = self._identificar_exames_faltantes(active_rules, collected_data)
        
        # Recomendações baseadas em probabilidade
        if probability >= 0.95:
            # ASMA CONFIRMADA
            recomendacoes.extend(self._recommendations_confirmed())
            
        elif probability >= 0.70:
            # ALTA SUSPEITA
            recomendacoes.extend(self._recommendations_high_suspicion(exames_faltantes))
            
        elif probability >= 0.30:
            # SUSPEITA MODERADA
            recomendacoes.extend(self._recommendations_moderate_suspicion(exames_faltantes))
            
        else:
            # BAIXA SUSPEITA
            recomendacoes.extend(self._recommendations_low_suspicion())
        
        # Educação sobre desencadeantes
        if tem_sintomas:
            recomendacoes.extend(self._educacao_desencadeantes())
        
        return recomendacoes
    
    def _identificar_exames_faltantes(self, active_rules: List[str], 
                                 collected_data: Dict) -> List[str]:
        """Identifica exames ainda não realizados"""
        faltantes = []
        exams = collected_data.get('exams', {})
        
        if 'R2' not in active_rules and 'espirometria' not in exams:
            faltantes.append('espirometria')
        
        if 'R3' not in active_rules and 'broncoprovocacao' not in exams:
            faltantes.append('broncoprovocacao')
        
        if 'R4' not in active_rules and 'feno' not in exams:
            faltantes.append('feno')
        
        if 'R5' not in active_rules and 'resposta_terapeutica' not in exams:
            faltantes.append('resposta_terapeutica')
        
        return faltantes
    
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
    
    def _educacao_desencadeantes(self) -> List[Recommendation]:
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
    
    def formatar_recomendacoes(self, recommendations: List[Recommendation]) -> str:
        """Formata recomendações para WhatsApp"""
        if not recommendations:
            return "Nenhuma recomendação adicional no momento."
        
        # Agrupar por prioridade
        urgentes = [r for r in recommendations if r.priority == "URGENTE"]
        altas = [r for r in recommendations if r.priority == "ALTA"]
        condutas = [r for r in recommendations if r.priority == "CONDUTA"]
        complementares = [r for r in recommendations if r.priority == "COMPLEMENTAR"]
        
        lines = ["⚕️ RECOMENDAÇÕES - ASMA\n"]
        
        if urgentes:
            lines.append("🔴 URGENTE")
            for rec in urgentes:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if condutas:
            lines.append("🟣 CONDUTA")
            for rec in condutas:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if altas:
            lines.append("🟠 ALTA PRIORIDADE")
            for rec in altas:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        if complementares:
            lines.append("🟡 COMPLEMENTAR")
            for rec in complementares:
                lines.append(f"• {rec.descricao}")
                lines.append(f"  → {rec.reason}")
                if rec.urgency:
                    lines.append(f"  ⏰ {rec.urgency}")
                lines.append("")
        
        return "\n".join(lines)
