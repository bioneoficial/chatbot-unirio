"""
Rules Engine - Motor de Regras para Diagnóstico de Tuberculose Pulmonar
Implementa as 5 regras diagnósticas e combinações especiais
"""

import logging
from typing import Dict, List, Tuple, Optional
from ontology import TB_RULES, SPECIAL_COMBINATIONS

logger = logging.getLogger(__name__)


class RulesEngine:
    """Motor de inferência baseado em regras para TB Pulmonar"""
    
    def __init__(self):
        self.rules = TB_RULES
        self.special_combinations = SPECIAL_COMBINATIONS
    
    def evaluate_all_rules(self, collected_data: Dict) -> Tuple[List[str], float, str]:
        """
        Avalia todas as regras e retorna regras ativas, probabilidade e explicação
        
        Args:
            collected_data: Dict com 'symptoms' e 'exams'
        
        Returns:
            (active_rules, probability, explanation)
        """
        active_rules = []
        
        # Avaliar cada regra
        for rule_id, rule in self.rules.items():
            if self._evaluate_rule(rule, collected_data):
                active_rules.append(rule_id)
                logger.info(f"Rule {rule_id} activated: {rule.name}")
        
        # Calcular probabilidade
        probability = self._calculate_probability(active_rules)
        
        # Gerar explicação
        explanation = self._generate_explanation(active_rules, probability)
        
        return active_rules, probability, explanation
    
    def _evaluate_rule(self, rule, collected_data: Dict) -> bool:
        """
        Avalia se uma regra específica está ativada
        
        Returns:
            True se a regra está ativada
        """
        if rule.id == 'R1':
            return self._evaluate_rule_1(collected_data)
        elif rule.id == 'R2':
            return self._evaluate_rule_2(collected_data)
        elif rule.id == 'R3':
            return self._evaluate_rule_3(collected_data)
        elif rule.id == 'R4':
            return self._evaluate_rule_4(collected_data)
        elif rule.id == 'R5':
            return self._evaluate_rule_5(collected_data)
        
        return False
    
    def _evaluate_rule_1(self, collected_data: Dict) -> bool:
        """
        Regra 1: Sintomas Clínicos (30%)
        Requer: tosse > 3 semanas + febre + perda de peso + sudorese noturna
        """
        symptoms = collected_data.get('symptoms', {})
        
        # Verificar tosse > 3 semanas
        tosse = symptoms.get('tosse_cronica', '')
        tosse_ok = False
        
        if 'semanas' in tosse:
            try:
                weeks = int(tosse.split()[0])
                tosse_ok = weeks >= 3
            except:
                tosse_ok = 'presente' in tosse
        else:
            tosse_ok = 'presente' in tosse
        
        # Verificar outros sintomas
        febre_ok = 'febre' in symptoms and symptoms['febre'] == 'presente'
        peso_ok = 'perda_peso' in symptoms and symptoms['perda_peso'] == 'presente'
        sudorese_ok = 'sudorese_noturna' in symptoms and symptoms['sudorese_noturna'] == 'presente'
        
        # TODOS os sintomas devem estar presentes
        result = tosse_ok and febre_ok and peso_ok and sudorese_ok
        
        if result:
            logger.info("✅ REGRA 1 ATIVADA: Sintomas clínicos completos")
        
        return result
    
    def _evaluate_rule_2(self, collected_data: Dict) -> bool:
        """
        Regra 2: Exames de Imagem (40%)
        Requer: Raio-X ou TC com alterações sugestivas
        """
        exams = collected_data.get('exams', {})
        
        # Verificar Raio-X
        raio_x = exams.get('raio_x_torax', '')
        raio_x_alterado = any(finding in raio_x.lower() for finding in [
            'condensacao', 'condensação', 'infiltrad', 'derrame', 'cavitacao', 'cavitação'
        ])
        
        # Verificar TC
        tc = exams.get('tomografia_torax', '')
        tc_alterada = any(finding in tc.lower() for finding in [
            'condensacao', 'condensação', 'infiltrad', 'derrame', 'cavitacao', 'cavitação'
        ])
        
        # PELO MENOS UM deve estar alterado
        result = raio_x_alterado or tc_alterada
        
        if result:
            logger.info("✅ REGRA 2 ATIVADA: Exames de imagem alterados")
        
        return result
    
    def _evaluate_rule_3(self, collected_data: Dict) -> bool:
        """
        Regra 3: IGRA Positivo (40%)
        """
        exams = collected_data.get('exams', {})
        igra = exams.get('igra', '')
        
        result = 'positivo' in igra.lower()
        
        if result:
            logger.info("✅ REGRA 3 ATIVADA: IGRA positivo")
        
        return result
    
    def _evaluate_rule_4(self, collected_data: Dict) -> bool:
        """
        Regra 4: PPD Positivo (40%)
        """
        exams = collected_data.get('exams', {})
        ppd = exams.get('ppd', '')
        
        result = 'positivo' in ppd.lower()
        
        if result:
            logger.info("✅ REGRA 4 ATIVADA: PPD positivo")
        
        return result
    
    def _evaluate_rule_5(self, collected_data: Dict) -> bool:
        """
        Regra 5: Exame Confirmatório (80%)
        Requer: Baciloscopia OU Cultura positiva
        """
        exams = collected_data.get('exams', {})
        
        baciloscopia = exams.get('baciloscopia', '')
        cultura = exams.get('cultura_escarro', '')
        
        baciloscopia_positiva = 'positivo' in baciloscopia.lower()
        cultura_positiva = 'positivo' in cultura.lower()
        
        # PELO MENOS UM deve ser positivo
        result = baciloscopia_positiva or cultura_positiva
        
        if result:
            logger.info("✅ REGRA 5 ATIVADA: Confirmação bacteriológica")
        
        return result
    
    def _calculate_probability(self, active_rules: List[str]) -> float:
        """
        Calcula probabilidade baseado nas regras ativas
        
        Verifica combinações especiais primeiro, depois usa máximo individual
        """
        if not active_rules:
            return 0.0
        
        # Verificar combinações especiais (ordenadas por maior probabilidade)
        active_set = frozenset(active_rules)
        
        # Ordenar combinações por probabilidade (maior primeiro)
        sorted_combos = sorted(self.special_combinations.items(), 
                              key=lambda x: x[1], 
                              reverse=True)
        
        for combo, probability in sorted_combos:
            if combo.issubset(active_set):
                logger.info(f"📊 Combinação especial detectada: {combo} = {probability*100}%")
                return probability
        
        # Nenhuma combinação especial, usar máxima probabilidade individual
        max_prob = max(self.rules[rule_id].probability for rule_id in active_rules)
        logger.info(f"📊 Probabilidade máxima individual: {max_prob*100}%")
        
        return max_prob
    
    def _generate_explanation(self, active_rules: List[str], probability: float) -> str:
        """
        Gera explicação textual das regras ativas
        """
        if not active_rules:
            return "Nenhuma regra diagnóstica ativada ainda."
        
        lines = ["📊 ANÁLISE DIAGNÓSTICA\n"]
        
        # Listar regras ativas
        for rule_id in active_rules:
            rule = self.rules[rule_id]
            lines.append(f"✅ {rule_id} - {rule.name}")
        
        # Listar regras inativas
        inactive = [rid for rid in self.rules.keys() if rid not in active_rules]
        for rule_id in inactive:
            rule = self.rules[rule_id]
            lines.append(f"⬜ {rule_id} - {rule.name} (não avaliado)")
        
        lines.append(f"\n📈 Probabilidade de TB Pulmonar: {int(probability*100)}%")
        
        # Classificação de risco
        if probability >= 0.95:
            lines.append("⚠️ DIAGNÓSTICO ALTAMENTE PROVÁVEL")
        elif probability >= 0.70:
            lines.append("⚠️ ALTA SUSPEITA CLÍNICA")
        elif probability >= 0.40:
            lines.append("🟡 SUSPEITA MODERADA")
        elif probability >= 0.30:
            lines.append("🟡 SUSPEITA INICIAL")
        else:
            lines.append("ℹ️ Baixa suspeita")
        
        return "\n".join(lines)
    
    def get_rule_details(self, rule_id: str) -> Optional[Dict]:
        """Retorna detalhes de uma regra específica"""
        if rule_id not in self.rules:
            return None
        
        rule = self.rules[rule_id]
        return {
            'id': rule.id,
            'name': rule.name,
            'description': rule.description,
            'probability': rule.probability,
            'requires_all': rule.requires_all
        }
    
    def get_all_rules_info(self) -> str:
        """Retorna informação sobre todas as regras"""
        lines = ["📋 REGRAS DE DIAGNÓSTICO - TUBERCULOSE PULMONAR\n"]
        
        for rule_id, rule in self.rules.items():
            lines.append(f"\n{rule_id} - {rule.name} ({int(rule.probability*100)}%)")
            lines.append(f"  {rule.description}")
        
        lines.append("\n🔗 COMBINAÇÕES ESPECIAIS:")
        for combo, prob in self.special_combinations.items():
            combo_str = " + ".join(sorted(combo))
            lines.append(f"  {combo_str} = {int(prob*100)}%")
        
        return "\n".join(lines)
    
    def suggest_next_evaluation(self, active_rules: List[str], collected_data: Dict) -> List[str]:
        """
        Sugere quais regras devem ser avaliadas a seguir
        
        Returns:
            Lista de IDs de regras pendentes
        """
        all_rules = set(self.rules.keys())
        active_set = set(active_rules)
        pending = all_rules - active_set
        
        # Priorizar baseado no potencial de aumentar probabilidade
        priority_order = []
        
        # Se R1 ativa, R5 é prioritário (95%)
        if 'R1' in active_set and 'R5' in pending:
            priority_order.append('R5')
        
        # Se R1 ativa, R2 é bom (70%)
        if 'R1' in active_set and 'R2' in pending:
            priority_order.append('R2')
        
        # Adicionar restantes
        priority_order.extend([r for r in pending if r not in priority_order])
        
        return priority_order
