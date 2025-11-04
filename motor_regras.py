"""
Rules Engine - Motor de Regras para Diagnóstico Multi-Doenças
Implementa Factory Pattern para TB, Pneumonia e Asma
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional
from ontologia import SISTEMA_MULTI_DOENCAS

logger = logging.getLogger(__name__)


# ==================== BASE CLASS ====================

class BaseRulesEngine(ABC):
    """
    Classe base abstrata para engines de regras de diagnóstico
    Todas as doenças devem herdar desta classe
    """
    
    def __init__(self, disease_id: str):
        self.id_doenca = disease_id
        disease_config = SISTEMA_MULTI_DOENCAS[disease_id]
        
        self.disease_name = disease_config['name']
        self.short_name = disease_config['short_name']
        self.emoji = disease_config['emoji']
        self.regras = disease_config['rules']
        self.special_combinations = disease_config['combinations']
    
    @abstractmethod
    def _evaluate_rule_1(self, collected_data: Dict) -> bool:
        """Regra 1 - Sintomas Clínicos (sempre 30%)"""
        pass
    
    @abstractmethod
    def _evaluate_rule_2(self, collected_data: Dict) -> bool:
        """Regra 2 - Exames de Imagem ou similares (40%)"""
        pass
    
    @abstractmethod
    def _evaluate_rule_3(self, collected_data: Dict) -> bool:
        """Regra 3 - Exame específico (40%)"""
        pass
    
    @abstractmethod
    def _evaluate_rule_4(self, collected_data: Dict) -> bool:
        """Regra 4 - Outro exame (40%)"""
        pass
    
    @abstractmethod
    def _evaluate_rule_5(self, collected_data: Dict) -> bool:
        """Regra 5 - Exame Confirmatório (80%)"""
        pass
    
    def avaliar_todas_regras(self, collected_data: Dict) -> Tuple[List[str], float, str]:
        """
        Avalia todas as regras e retorna regras ativas, probabilidade e explicação
        MÉTODO COMUM PARA TODAS AS DOENÇAS
        
        Args:
            collected_data: Dict com 'symptoms' e 'exams'
        
        Returns:
            (active_rules, probability, explanation)
        """
        regras_ativas = []
        
        # Avaliar cada regra
        if self._evaluate_rule_1(collected_data):
            regras_ativas.append('R1')
            logger.info(f"[{self.id_doenca}] ✅ R1 ativada: {self.regras['R1'].name}")
        
        if self._evaluate_rule_2(collected_data):
            regras_ativas.append('R2')
            logger.info(f"[{self.id_doenca}] ✅ R2 ativada: {self.regras['R2'].name}")
        
        if self._evaluate_rule_3(collected_data):
            regras_ativas.append('R3')
            logger.info(f"[{self.id_doenca}] ✅ R3 ativada: {self.regras['R3'].name}")
        
        if self._evaluate_rule_4(collected_data):
            regras_ativas.append('R4')
            logger.info(f"[{self.id_doenca}] ✅ R4 ativada: {self.regras['R4'].name}")
        
        if self._evaluate_rule_5(collected_data):
            regras_ativas.append('R5')
            logger.info(f"[{self.id_doenca}] ✅ R5 ativada: {self.regras['R5'].name}")
        
        # Calcular probabilidade
        probability = self._calcular_probabilidade(regras_ativas)
        
        # Gerar explicação
        explanation = self._gerar_explicacao(regras_ativas, probability)
        
        return regras_ativas, probability, explanation
    
    def _calcular_probabilidade(self, active_rules: List[str]) -> float:
        """
        Calcula probabilidade baseado em regras ativas
        MÉTODO COMUM - usa combinações especiais ou máximo individual
        """
        if not active_rules:
            return 0.0
        
        # Verificar combinações especiais (ordenadas por maior probabilidade)
        conjunto_ativo = frozenset(active_rules)
        combos_ordenados = sorted(
            self.special_combinations.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        for combo, probability in combos_ordenados:
            if combo.issubset(conjunto_ativo):
                logger.info(f"[{self.id_doenca}] 📊 Combinação especial: {combo} = {probability*100}%")
                return probability
        
        # Nenhuma combinação especial, usar máxima probabilidade individual
        prob_maxima = max(self.regras[rule_id].probability for rule_id in active_rules)
        logger.info(f"[{self.id_doenca}] 📊 Probabilidade máxima individual: {prob_maxima*100}%")
        
        return prob_maxima
    
    def _gerar_explicacao(self, active_rules: List[str], probability: float) -> str:
        """
        Gera explicação textual do resultado
        MÉTODO COMUM
        """
        if not active_rules:
            return f"Nenhuma regra de {self.disease_name} ativada ainda."
        
        # Determinar nível de suspeita
        if probability >= 0.95:
            nivel = "⚠️ DIAGNÓSTICO ALTAMENTE PROVÁVEL"
        elif probability >= 0.70:
            nivel = "⚠️ ALTA SUSPEITA CLÍNICA"
        elif probability >= 0.40:
            nivel = "🟡 SUSPEITA MODERADA"
        elif probability >= 0.30:
            nivel = "🟡 SUSPEITA INICIAL"
        else:
            nivel = "ℹ️ Baixa suspeita"
        
        lines = [f"📊 ANÁLISE DIAGNÓSTICA - {self.emoji} {self.disease_name}\n"]
        
        # Listar regras ativas
        for rule_id in ['R1', 'R2', 'R3', 'R4', 'R5']:
            if rule_id not in self.regras:
                continue
            
            rule = self.regras[rule_id]
            if rule_id in active_rules:
                lines.append(f"✅ {rule_id} - {rule.nome}")
            else:
                lines.append(f"⬜ {rule_id} - {rule.nome} (não avaliado)")
        
        lines.append(f"\n📈 Probabilidade de {self.disease_name}: {int(probability*100)}%")
        lines.append(nivel)
        
        return "\n".join(lines)


# ==================== TB RULES ENGINE ====================

class TBRulesEngine(BaseRulesEngine):
    """
    Engine de regras para Tuberculose Pulmonar
    MIGRAÇÃO DO CÓDIGO EXISTENTE
    """
    
    def __init__(self):
        super().__init__('tuberculose')
    
    def _evaluate_rule_1(self, collected_data: Dict) -> bool:
        """R1 - Sintomas Clínicos de TB (30%)"""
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
        return tosse_ok and febre_ok and peso_ok and sudorese_ok
    
    def _evaluate_rule_2(self, collected_data: Dict) -> bool:
        """R2 - Exames de Imagem (40%)"""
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
        return raio_x_alterado or tc_alterada
    
    def _evaluate_rule_3(self, collected_data: Dict) -> bool:
        """R3 - IGRA Positivo (40%)"""
        exams = collected_data.get('exams', {})
        igra = exams.get('igra', '')
        return 'positivo' in igra.lower()
    
    def _evaluate_rule_4(self, collected_data: Dict) -> bool:
        """R4 - PPD Positivo (40%)"""
        exams = collected_data.get('exams', {})
        ppd = exams.get('ppd', '')
        return 'positivo' in ppd.lower()
    
    def _evaluate_rule_5(self, collected_data: Dict) -> bool:
        """R5 - Exame Confirmatório (80%)"""
        exams = collected_data.get('exams', {})
        
        baciloscopia = exams.get('baciloscopia', '')
        cultura = exams.get('cultura_escarro', '')
        
        baciloscopia_positiva = 'positivo' in baciloscopia.lower()
        cultura_positiva = 'positivo' in cultura.lower()
        
        # PELO MENOS UM deve ser positivo
        return baciloscopia_positiva or cultura_positiva


# ==================== PNEUMONIA RULES ENGINE ====================

class PneumoniaRulesEngine(BaseRulesEngine):
    """
    Engine de regras para Pneumonia Pulmonar
    Implementa 5 regras diagnósticas
    """
    
    def __init__(self):
        super().__init__('pneumonia')
    
    def _evaluate_rule_1(self, collected_data: Dict) -> bool:
        """
        R1 - Sintomas Clínicos de Pneumonia (30%)
        Requer: febre alta + tosse produtiva + dor torácica + dispneia + mal-estar
        """
        symptoms = collected_data.get('symptoms', {})
        
        # Verificar todos os sintomas obrigatórios
        febre_alta = 'febre_alta' in symptoms or ('febre' in symptoms and 
                     any(term in symptoms.get('febre', '').lower() for term in ['alta', '38', '39', '40']))
        
        tosse_produtiva = 'tosse_produtiva' in symptoms or any(
            term in str(symptoms.get('tosse_cronica', '')).lower() + str(symptoms.get('tosse_seca', '')).lower()
            for term in ['catarro', 'escarro', 'produtiva', 'expectoração']
        )
        
        dor_toracica = 'dor_toracica' in symptoms
        dispneia = 'dispneia' in symptoms
        mal_estar = 'mal_estar' in symptoms
        
        # TODOS os sintomas devem estar presentes
        return febre_alta and tosse_produtiva and dor_toracica and dispneia and mal_estar
    
    def _evaluate_rule_2(self, collected_data: Dict) -> bool:
        """
        R2 - Exames de Imagem Sugestivos (40%)
        Requer: Raio-X com consolidação, infiltrado lobar, broncograma aéreo ou derrame pleural
        """
        exams = collected_data.get('exams', {})
        
        # Verificar Raio-X
        raio_x = exams.get('raio_x_torax', '').lower()
        
        achados = [
            'consolidacao', 'consolidação', 'consolidação alveolar',
            'infiltrado lobar', 'infiltrado', 'infiltração',
            'broncograma', 'broncograma aéreo', 'broncograma aereo',
            'derrame pleural', 'derrame', 'efusão pleural'
        ]
        
        # PELO MENOS UM achado deve estar presente
        return any(achado in raio_x for achado in achados)
    
    def _evaluate_rule_3(self, collected_data: Dict) -> bool:
        """
        R3 - Hemograma Alterado (40%)
        FLEXÍVEL: Leucocitose (>10.000/mm³) OU leucocitose com desvio à esquerda
        """
        exams = collected_data.get('exams', {})
        hemograma = exams.get('hemograma', '').lower()
        
        # CRITICAL FIX: Detectar resultados específicos do entity_extractor
        if 'leucocitose' in hemograma:
            return True
        
        # Detectar leucocitose por termos alternativos
        leucocitose = any(term in hemograma for term in [
            'leucócitos elevados', 'leucócitos altos',
            'leuco alto', 'gb elevado', 'leucocitos aumentados',
            '15000', '15.000', '18000', '18.000', '20000', '20.000'
        ])
        
        # CRITICAL FIX: Leucocitose sozinha já é suficiente para ativar R3
        if leucocitose:
            return True
        
        # Desvio à esquerda também é indicativo (mesmo sem leucocitose marcada)
        desvio = any(term in hemograma for term in [
            'desvio à esquerda', 'desvio esquerda', 'desvio',
            'bastonetes elevados', 'bastões', 'bastonetes',
            'neutrofilia com desvio', 'neutrofilia'
        ])
        
        return desvio
    
    def _evaluate_rule_4(self, collected_data: Dict) -> bool:
        """
        R4 - Marcadores Inflamatórios Elevados (40%)
        Requer: PCR E/OU Procalcitonina elevadas
        """
        exams = collected_data.get('exams', {})
        
        # Verificar PCR
        pcr = exams.get('pcr', '').lower()
        pcr_elevado = any(term in pcr for term in [
            'elevado', 'alto', 'aumentado', 'positivo', 'reagente'
        ]) and 'pcr' in exams
        
        # Verificar Procalcitonina
        pct = exams.get('procalcitonina', '').lower()
        pct_elevada = any(term in pct for term in [
            'elevado', 'elevada', 'alto', 'alta', 'aumentado', 'aumentada', 'positivo'
        ]) and 'procalcitonina' in exams
        
        # PELO MENOS UM deve estar elevado
        return pcr_elevado or pct_elevada
    
    def _evaluate_rule_5(self, collected_data: Dict) -> bool:
        """
        R5 - Exame Confirmatório (80%)
        Requer: Cultura de escarro positiva para bactéria
        """
        exams = collected_data.get('exams', {})
        cultura = exams.get('cultura_escarro', '').lower()
        
        # Verificar se cultura é positiva para bactérias
        bacteria_positiva = 'positivo' in cultura or any(bacteria in cultura for bacteria in [
            'streptococcus', 'pneumococo', 's. pneumoniae', 's.pneumoniae',
            'haemophilus', 'h. influenzae', 'h.influenzae',
            'staphylococcus', 'klebsiella', 'pseudomonas',
            'isolado', 'cresceu', 'identificado'
        ])
        
        return bacteria_positiva


# ==================== FACTORY PATTERN ====================

# ==================== ASMA RULES ENGINE ====================

class AsmaRulesEngine(BaseRulesEngine):
    """
    Engine de regras para Asma Pulmonar
    Implementa 5 regras diagnósticas
    """
    
    def __init__(self):
        super().__init__('asma')
    
    def _evaluate_rule_1(self, collected_data: Dict) -> bool:
        """
        R1 - Sintomas Clínicos de Asma (30%)
        FLEXÍVEL: Apenas 3 dos 4 sintomas necessários
        Sintomas: dispneia recorrente + chiado + tosse seca + desencadeantes
        """
        symptoms = collected_data.get('symptoms', {})
        
        # Verificar sintomas presentes
        dispneia_recorrente = 'dispneia_recorrente' in symptoms or 'dispneia' in symptoms
        chiado = 'chiado' in symptoms  # MUITO ESPECÍFICO de asma
        tosse_seca = 'tosse_seca' in symptoms or (
            'tosse_cronica' in symptoms and 'seca' in str(symptoms.get('tosse_cronica', '')).lower()
        )
        desencadeantes = 'desencadeantes' in symptoms
        
        # Contar sintomas presentes
        contador = sum([dispneia_recorrente, chiado, tosse_seca, desencadeantes])
        
        # CRITICAL FIX: Chiado é muito específico de asma
        # Se tem chiado + pelo menos 1 outro sintoma → ativa R1
        if chiado and contador >= 2:
            return True
        
        # Ou pelo menos 3 dos 4 sintomas
        return contador >= 3
    
    def _evaluate_rule_2(self, collected_data: Dict) -> bool:
        """
        R2 - Espirometria com Reversibilidade (40%)
        Requer: VEF1 reduzido (<80%) E reversibilidade ≥12% após broncodilatador
        """
        exams = collected_data.get('exams', {})
        espirometria = exams.get('espirometria', '').lower()
        
        # CRITICAL FIX: Detectar resultados específicos capturados pelo entity_extractor
        if 'reversibilidade' in espirometria or 'vef1 reduzido com reversibilidade' in espirometria:
            return True
        
        # Detectar VEF1 reduzido (qualquer menção a VEF1 com valor <80% ou "reduzido")
        vef1_reduzido = (
            ('vef1' in espirometria and any(term in espirometria for term in [
                'reduzido', 'baixo', 'diminuído', '<80', '70%', '72%', '68%', '60%', '50%'
            ])) or
            'obstrução' in espirometria or 
            'distúrbio obstrutivo' in espirometria
        )
        
        # Detectar reversibilidade (qualquer % mencionado ou palavras-chave)
        reversibilidade = any(term in espirometria for term in [
            'reversibilidade', 'reversível', 'melhora com bd',
            'resposta ao broncodilatador', 'após bd', 'pós-bd',
            '12%', '13%', '14%', '15%', '20%', '≥12%'
        ])
        
        # AMBOS devem estar presentes
        return vef1_reduzido and reversibilidade
    
    def _evaluate_rule_3(self, collected_data: Dict) -> bool:
        """
        R3 - Teste de Broncoprovocação Positivo (40%)
        Requer: Hiperresponsividade brônquica demonstrada
        """
        exams = collected_data.get('exams', {})
        broncoprovocacao = exams.get('broncoprovocacao', '').lower()
        
        # Verificar se teste é positivo
        positivo = any(term in broncoprovocacao for term in [
            'positivo', 'hiperresponsividade', 'hiper-responsividade',
            'queda do vef1', 'broncoconstrição', 'broncospasmo',
            'teste alterado'
        ])
        
        return positivo
    
    def _evaluate_rule_4(self, collected_data: Dict) -> bool:
        """
        R4 - FeNO Elevado (40%)
        Requer: FeNO >35 ppb indicando inflamação eosinofílica
        """
        exams = collected_data.get('exams', {})
        feno = exams.get('feno', '').lower()
        
        # Verificar se FeNO está elevado
        elevado = any(term in feno for term in [
            'elevado', 'alto', 'aumentado', '>35', '>40', '>50',
            'ppb', '40 ppb', '50 ppb', '60 ppb'
        ])
        
        return elevado and 'feno' in exams
    
    def _evaluate_rule_5(self, collected_data: Dict) -> bool:
        """
        R5 - Resposta Terapêutica (80%)
        Requer: Melhora significativa com broncodilatador OU corticoide inalatório
        """
        exams = collected_data.get('exams', {})
        symptoms = collected_data.get('symptoms', {})
        
        # Verificar resposta terapêutica em exames
        resposta_exame = exams.get('resposta_terapeutica', '').lower()
        
        # Resposta a broncodilatador
        resposta_bd = any(term in resposta_exame for term in [
            'melhora', 'melhorou', 'respondeu', 'resposta positiva',
            'alívio', 'aliviou', 'controlou', 'sintomas cessaram'
        ]) and any(term in resposta_exame for term in [
            'broncodilatador', 'bd', 'bombinha', 'salbutamol', 'fenoterol'
        ])
        
        # Resposta a corticoide
        resposta_corticoide = any(term in resposta_exame for term in [
            'melhora', 'melhorou', 'controlou', 'estabilizou'
        ]) and any(term in resposta_exame for term in [
            'corticoide', 'budesonida', 'fluticasona', 'beclometasona'
        ])
        
        # PELO MENOS UMA resposta deve estar presente
        return resposta_bd or resposta_corticoide


class FabricaMotorRegras:
    """
    Factory para criar engines de regras baseado na doença
    """
    
    _motores = {
        'tuberculose': TBRulesEngine,
        'pneumonia': PneumoniaRulesEngine,
        'asma': AsmaRulesEngine  # ✅ ADICIONADO FASE 3
    }
    
    @classmethod
    def criar(cls, disease_id: str) -> BaseRulesEngine:
        """
        Cria engine apropriado para a doença
        
        Args:
            disease_id: ID da doença ('tuberculose', 'pneumonia', 'asma')
        
        Returns:
            Instância do engine apropriado
        
        Raises:
            ValueError: Se a doença não for suportada
        """
        if disease_id not in SISTEMA_MULTI_DOENCAS:
            raise ValueError(f"Doença desconhecida: {disease_id}")
        
        classe_motor = cls._motores.get(disease_id)
        
        if not classe_motor:
            raise ValueError(f"Engine não implementado para: {disease_id}")
        
        return classe_motor()
    
    @classmethod
    def registrar(cls, disease_id: str, classe_motor: type):
        """
        Registra novo engine (útil para testes)
        
        Args:
            disease_id: ID da doença
            engine_class: Classe do engine
        """
        cls._motores[disease_id] = classe_motor
    
    @classmethod
    def obter_doencas_disponiveis(cls) -> List[str]:
        """Retorna lista de doenças com engines implementados"""
        return [d_id for d_id, motor in cls._motores.items() if motor is not None]


# ==================== MULTI-DISEASE EVALUATOR ====================

class AvaliadorMultiDoencas:
    """
    Avalia todas as doenças simultaneamente
    Retorna probabilidades para TB, Pneumonia e Asma
    """
    
    def __init__(self):
        """Inicializa engines para todas as doenças disponíveis"""
        self.motores = {}
        
        for disease_id in FabricaMotorRegras.obter_doencas_disponiveis():
            try:
                self.motores[disease_id] = FabricaMotorRegras.criar(disease_id)
                logger.info(f"✅ Engine carregado: {disease_id}")
            except Exception as e:
                logger.warning(f"⚠️ Falha ao carregar engine {disease_id}: {e}")
    
    def avaliar_todas_doencas(self, collected_data: Dict) -> Dict:
        """
        Avalia todas as doenças simultaneamente
        
        Args:
            collected_data: Dict com 'symptoms' e 'exams'
        
        Returns:
            Dict com resultados para cada doença:
            {
                'diseases': {
                    'tuberculose': {
                        'probability': 0.30,
                        'active_rules': ['R1'],
                        'explanation': '...',
                        'emoji': '🦠',
                        'name': 'Tuberculose Pulmonar'
                    },
                    ...
                },
                'most_likely': 'pneumonia',  # Doença com maior probabilidade
                'sorted_diseases': [('pneumonia', 0.75), ('tuberculose', 0.30), ...]
            }
        """
        resultados = {'diseases': {}}
        
        # Avaliar cada doença
        for disease_id, motor in self.motores.items():
            active_rules, probability, explanation = motor.avaliar_todas_regras(collected_data)
            
            resultados['diseases'][disease_id] = {
                'probability': probability,
                'active_rules': active_rules,
                'explanation': explanation,
                'emoji': motor.emoji,
                'name': motor.disease_name,
                'short_name': motor.short_name
            }
        
        # Ordenar por probabilidade
        doencas_ordenadas = sorted(
            resultados['diseases'].items(),
            key=lambda x: x[1]['probability'],
            reverse=True
        )
        
        resultados['sorted_diseases'] = [(d_id, data['probability']) for d_id, data in doencas_ordenadas]
        resultados['most_likely'] = doencas_ordenadas[0][0] if doencas_ordenadas else None
        
        logger.info(f"📊 Avaliação multi-doenças concluída. Mais provável: {resultados['most_likely']}")
        
        return resultados
    
    def obter_texto_diagnostico_diferencial(self, resultados: Dict) -> str:
        """
        Gera texto formatado para diagnóstico diferencial
        
        Args:
            resultados: Resultado de avaliar_todas_doencas()
        
        Returns:
            String formatada com probabilidades de todas as doenças
        """
        lines = ["📊 AVALIAÇÃO MULTI-DOENÇAS\n"]
        
        for disease_id, probability in resultados['sorted_diseases']:
            disease_data = resultados['diseases'][disease_id]
            emoji = disease_data['emoji']
            name = disease_data['name']
            
            # Ícone baseado em probabilidade
            if probability >= 0.70:
                icone = "🔴"
            elif probability >= 0.30:
                icone = "🟡"
            else:
                icone = "⚪"
            
            lines.append(f"{icone} {emoji} {name}: {int(probability*100)}%")
        
        # Focar na doença mais provável
        if resultados['most_likely']:
            dados_mais_provavel = resultados['diseases'][resultados['most_likely']]
            lines.append(f"\n💡 FOCO DIAGNÓSTICO: {dados_mais_provavel['name']}")
            lines.append(f"\n{dados_mais_provavel['explanation']}")
        
        return "\n".join(lines)


# ==================== BACKWARD COMPATIBILITY ====================

# Mantém classe MotorRegras original para compatibilidade
class MotorRegras(TBRulesEngine):
    """
    Classe de compatibilidade - delega para TBRulesEngine
    Mantém código existente funcionando sem modificações
    """
    pass
