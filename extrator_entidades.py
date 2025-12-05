"""
Entity Extractor - Extrai sintomas e exames das mensagens do médico
Refatorado para suportar múltiplas doenças (TB, Pneumonia, Asma)
"""

import re
import logging
from typing import List, Dict, Optional, Tuple, Set
from ontologia import (
    SISTEMA_MULTI_DOENCAS, 
    TB_SYMPTOMS, TB_EXAMS,  # Backward compatibility
    obter_sintoma_por_texto, obter_exame_por_texto
)

logger = logging.getLogger(__name__)


class ExtratorEntidades:
    """Extrai entidades médicas de texto em português para múltiplas doenças"""
    
    def __init__(self):
        # Padrões para identificar duração de tosse
        self.padroes_duracao = [
            r'(\d+)\s*(semana|semanas)',
            r'(\d+)\s*(mês|meses|mes)',
            r'(\d+)\s*(dia|dias)',
            r'há\s*(\d+)\s*(semana|semanas|mês|meses|mes|dia|dias)',
            r'(\d+)\s*sem',  # abreviação
        ]
        
        # Padrões para resultados positivos/negativos
        self.padroes_positivos = [
            r'positiv',
            r'\+',
            r'reagente',
            r'detectado',
            r'presente',
        ]
        
        self.padroes_negativos = [
            r'negativ',
            r'\-',
            r'não.?reagente',
            r'não.?detectado',
            r'ausente',
        ]
        
        # Padrões para achados radiológicos
        self.achados_imagem = {
            'condensacao': [r'condensação', r'condensacao', r'infiltrad', r'opacidade'],
            'derrame': [r'derrame.*pleural', r'efusão.*pleural'],
            'cavitacao': [r'cavitação', r'cavitacao', r'caverna'],
            'consolidacao': [r'consolidação', r'consolidacao'],  # Pneumonia
            'broncograma': [r'broncograma.*aéreo', r'broncograma'],  # Pneumonia
            'normal': [r'normal', r'sem.?alterações', r'sem.?alteracao']
        }
        
        # Agregador de todos os sintomas/exames de todas as doenças
        self.todos_sintomas = {}
        self.todos_exames = {}
        
        for disease_id, disease_data in SISTEMA_MULTI_DOENCAS.items():
            self.todos_sintomas.update(disease_data['symptoms'])
            self.todos_exames.update(disease_data['exams'])
        
        # Padrões específicos de tipos de tosse para diagnóstico diferencial
        self.tipos_tosse = {
            'seca': [r'tosse seca', r'tosse sem catarro', r'tosse improdutiva', r'tosse irritativa'],
            'produtiva': [r'tosse produtiva', r'tosse com catarro', r'tosse com expectoração', 
                         r'catarro', r'escarro', r'expectoração', r'catarro amarelo', r'catarro verde'],
            'cronica': [r'tosse.*(\d+)\s*(semana|mes)', r'tosse crônica', r'tosse persistente', r'tosse há']
        }
    
    def extrair_sintomas(self, text: str) -> Dict[str, str]:
        """
        Extrai sintomas do texto
        
        Returns:
            Dict com sintomas encontrados e seus valores
        """
        texto_minusculo = text.lower()
        sintomas_encontrados = {}
        
        # Verificar cada sintoma da ontologia
        for symptom_id, symptom in TB_SYMPTOMS.items():
            if symptom.corresponde(text):
                # Caso especial: tosse com duração
                if symptom_id == 'tosse_cronica':
                    duration_weeks = self._extrair_duracao(texto_minusculo)
                    if duration_weeks is not None:
                        sintomas_encontrados[symptom_id] = f"{duration_weeks} semanas"
                        logger.info(f"Extracted: tosse há {duration_weeks} semanas")
                    else:
                        sintomas_encontrados[symptom_id] = "presente"
                        logger.info(f"Extracted: tosse (duração não especificada)")
                else:
                    # Outros sintomas: apenas marcar como presente
                    sintomas_encontrados[symptom_id] = "presente"
                    logger.info(f"Extracted symptom: {symptom_id}")
        
        return sintomas_encontrados
    
    def extrair_exames(self, text: str) -> Dict[str, str]:
        """
        Extrai exames e seus resultados do texto
        
        Returns:
            Dict com exames encontrados e seus resultados
        """
        texto_minusculo = text.lower()
        exames_encontrados = {}
        
        # Verificar cada exame da ontologia
        for exam_id, exam in TB_EXAMS.items():
            if exam.corresponde(text):
                # Determinar resultado do exame
                if exam.tipo.value == 'imagem':
                    result = self._extrair_resultado_imagem(texto_minusculo)
                else:
                    result = self._extrair_resultado_laboratorio(texto_minusculo)
                
                exames_encontrados[exam_id] = result
                logger.info(f"Extracted exam: {exam_id} = {result}")
        
        return exames_encontrados
    
    def _extrair_duracao(self, text: str) -> Optional[int]:
        """
        Extrai duração em semanas da tosse
        
        Returns:
            Duração em semanas ou None
        """
        for pattern in self.padroes_duracao:
            match = re.search(pattern, text)
            if match:
                number = int(match.group(1))
                unit = match.group(2) if len(match.groups()) > 1 else 'semana'
                
                # Converter para semanas
                if 'dia' in unit:
                    weeks = number / 7
                elif 'mês' in unit or 'mes' in unit:
                    weeks = number * 4
                else:  # semanas
                    weeks = number
                
                return int(weeks)
        
        return None
    
    def _extrair_resultado_laboratorio(self, text: str) -> str:
        """
        Extrai resultado de exame laboratorial com detalhes específicos
        MULTI-DISEASE: Cobre TODOS os exames das 3 doenças (TB, Pneumonia, Asma)
        """
        texto_minusculo = text.lower()
        
        # ==================== TUBERCULOSE EXAMS ====================
        
        # Baciloscopia (BAAR)
        if 'baciloscopia' in texto_minusculo or 'baar' in texto_minusculo:
            if any(term in texto_minusculo for term in ['positiv', '+++', '++', '+', 'baar+']):
                # Detectar intensidade
                if '+++' in texto_minusculo:
                    return 'positivo +++'
                elif '++' in texto_minusculo:
                    return 'positivo ++'
                elif '+' in texto_minusculo:
                    return 'positivo +'
                return 'positivo'
            if any(term in texto_minusculo for term in ['negativ', 'baar-', 'não visualizado']):
                return 'negativo'
        
        # IGRA / Quantiferon
        if 'igra' in texto_minusculo or 'quantiferon' in texto_minusculo:
            if any(term in texto_minusculo for term in ['positiv', 'reagente', 'detectado']):
                return 'positivo'
            if any(term in texto_minusculo for term in ['negativ', 'não reagente', 'não detectado']):
                return 'negativo'
        
        # PPD / Prova Tuberculínica
        if 'ppd' in texto_minusculo or 'tuberculínica' in texto_minusculo or 'tuberculinica' in texto_minusculo or 'mantoux' in texto_minusculo:
            # Detectar valores em mm
            mm_match = re.search(r'(\d+)\s*mm', texto_minusculo)
            if mm_match:
                mm = int(mm_match.group(1))
                if mm >= 10:
                    return f'positivo ({mm}mm)'
                elif mm >= 5:
                    return f'reator fraco ({mm}mm)'
                else:
                    return f'não reator ({mm}mm)'
            
            # Termos qualitativos
            if any(term in texto_minusculo for term in ['positiv', 'reator', 'induração ≥']):
                return 'positivo'
            if any(term in texto_minusculo for term in ['negativ', 'não reator', 'induração <']):
                return 'negativo'
        
        # ==================== PNEUMONIA EXAMS ====================
        
        # Hemograma
        if 'hemograma' in texto_minusculo or 'leucocit' in texto_minusculo or 'leucogram' in texto_minusculo:
            if any(term in texto_minusculo for term in ['leucocitose', 'leucócitos elevados', 'leucócitos alto', '18000', '18.000', '15000', '15.000', '20000', '20.000']):
                return 'leucocitose'
            if any(term in texto_minusculo for term in ['leucopenia', 'leucócitos baixo']):
                return 'leucopenia'
            if 'desvio' in texto_minusculo:
                return 'leucocitose com desvio à esquerda'
        
        # PCR (Proteína C Reativa)
        if 'pcr' in texto_minusculo or 'proteína c reativa' in texto_minusculo:
            if any(term in texto_minusculo for term in ['elevad', 'alt', 'aumentad', '>10', '>20', '>50']):
                return 'PCR elevada'
            if any(term in texto_minusculo for term in ['normal', 'negativ', '<5', '<10']):
                return 'PCR normal'
        
        # Procalcitonina
        if 'procalcitonina' in texto_minusculo or 'pct' in texto_minusculo:
            if any(term in texto_minusculo for term in ['elevad', 'alt', 'aumentad', '>0.5', '>1', '>2']):
                return 'procalcitonina elevada'
            if any(term in texto_minusculo for term in ['normal', 'negativ', '<0.5']):
                return 'procalcitonina normal'
        
        # Cultura de escarro (Pneumonia)
        if 'cultura' in texto_minusculo and 'escarro' in texto_minusculo:
            # Detectar bactérias específicas
            bacterias_encontradas = []
            if any(b in texto_minusculo for b in ['streptococcus', 'pneumococo', 's. pneumoniae']):
                bacterias_encontradas.append('S. pneumoniae')
            if any(b in texto_minusculo for b in ['haemophilus', 'h. influenzae']):
                bacterias_encontradas.append('H. influenzae')
            if any(b in texto_minusculo for b in ['staphylococcus', 's. aureus']):
                bacterias_encontradas.append('S. aureus')
            if any(b in texto_minusculo for b in ['klebsiella']):
                bacterias_encontradas.append('Klebsiella')
            
            if bacterias_encontradas:
                return f'positiva ({", ".join(bacterias_encontradas)})'
            
            if any(term in texto_minusculo for term in ['positiv', 'crescimento', 'isolado']):
                return 'positiva'
            if any(term in texto_minusculo for term in ['negativ', 'sem crescimento']):
                return 'negativa'
        
        # ==================== ASMA EXAMS ====================
        
        # Espirometria
        if 'espirometria' in texto_minusculo:
            tem_vef1_reduzido = any(term in texto_minusculo for term in ['vef1 reduzido', 'vef1 baixo', 'vef1 <', 'vef1<', 'vef1 diminuído', 'obstrução'])
            tem_reversibilidade = any(term in texto_minusculo for term in ['reversibilidade', 'reversível', 'reversivel', 'melhora com broncodilatador', 'resposta ao bd', '12%', '15%', '20%'])
            
            if tem_vef1_reduzido and tem_reversibilidade:
                return 'VEF1 reduzido com reversibilidade'
            elif tem_reversibilidade:
                return 'reversibilidade positiva'
            elif tem_vef1_reduzido:
                return 'VEF1 reduzido'
            elif 'normal' in texto_minusculo:
                return 'normal'
        
        # Broncoprovocação
        if 'broncoprovoca' in texto_minusculo or 'teste de bronco' in texto_minusculo:
            if any(term in texto_minusculo for term in ['positiv', 'hiperresponsividade', 'queda do vef1', 'broncoconstrição']):
                return 'positivo (hiperresponsividade)'
            if any(term in texto_minusculo for term in ['negativ', 'sem hiperresponsividade', 'normal']):
                return 'negativo'
        
        # FeNO (Fração Exalada de Óxido Nítrico)
        if 'feno' in texto_minusculo or 'óxido nítrico' in texto_minusculo or 'oxido nitrico' in texto_minusculo:
            # Detectar valores
            ppb_match = re.search(r'(\d+)\s*ppb', texto_minusculo)
            if ppb_match:
                ppb = int(ppb_match.group(1))
                if ppb > 50:
                    return f'muito elevado ({ppb} ppb)'
                elif ppb > 35:
                    return f'elevado ({ppb} ppb)'
                else:
                    return f'normal ({ppb} ppb)'
            
            if any(term in texto_minusculo for term in ['elevad', 'alt', '>35', '>50']):
                return 'elevado'
            if any(term in texto_minusculo for term in ['normal', '<25', '<35']):
                return 'normal'
        
        # Resposta Terapêutica
        if 'resposta' in texto_minusculo and any(t in texto_minusculo for t in ['terapêutica', 'terapeutica', 'tratamento', 'medicação', 'medicacao']):
            if any(term in texto_minusculo for term in ['melhor', 'boa', 'positiva', 'controlou', 'aliviou']):
                # Detectar qual medicação
                if any(m in texto_minusculo for m in ['broncodilatador', 'bd', 'salbutamol', 'fenoterol']):
                    return 'melhora com broncodilatador'
                if any(m in texto_minusculo for m in ['corticoide', 'budesonida', 'fluticasona']):
                    return 'melhora com corticoide'
                return 'resposta positiva'
            if any(term in texto_minusculo for term in ['sem melhora', 'não melhorou', 'refratário', 'refrataria']):
                return 'sem resposta'
        
        # IgE Total (Asma)
        if 'ige' in texto_minusculo and 'total' in texto_minusculo:
            if any(term in texto_minusculo for term in ['elevad', 'alt', 'aumentad', '>100', '>200']):
                return 'IgE elevado'
            if any(term in texto_minusculo for term in ['normal', '<100']):
                return 'IgE normal'
        
        # ==================== GENERIC PATTERNS ====================
        
        # Verificar padrões positivos genéricos
        for pattern in self.padroes_positivos:
            if re.search(pattern, text):
                return 'positivo'
        
        # Verificar padrões negativos genéricos
        for pattern in self.padroes_negativos:
            if re.search(pattern, text):
                return 'negativo'
        
        # Padrão: se menciona o exame sem resultado específico
        return 'realizado'
    
    def _extrair_resultado_imagem(self, text: str) -> str:
        """
        Extrai achados de exame de imagem
        """
        achados = []
        
        for finding_type, patterns in self.achados_imagem.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    achados.append(finding_type)
                    break
        
        if 'normal' in achados:
            return 'normal'
        elif achados:
            return ', '.join(achados)
        else:
            return 'realizado'
    
    def extrair_confirmacao(self, text: str) -> Optional[bool]:
        """
        Identifica confirmação (sim/não) em mensagens
        
        Returns:
            True (sim), False (não), ou None (inconclusivo)
        """
        texto_minusculo = text.lower().strip()
        
        # Padrões afirmativos (mais flexíveis)
        padroes_sim = [
            r'^sim\b',           # "sim", "sim ele tem", etc.
            r'^s$',
            r'^yes\b',
            r'^afirmativ',
            r'^confirmo',
            r'^correto',
            r'^isso mesmo',
            r'^exato',
            r'^possui',          # "possui", "possui sim"
            r'^tem sim',         # "tem sim"
            r'^apresenta',       # "apresenta", "apresenta sim"
            r'^positivo',        # "positivo"
            r'\bsim\b.*\bsim\b', # "sim ele tem sim"
            r'^com certeza',
            r'^claro',
            r'^isso$',
            r'^verdade',
            r'^é isso',
            r'^exatamente',
        ]
        
        # Padrões negativos (mais flexíveis)
        padroes_nao = [
            r'^não\b',           # "não", "não tem", etc.
            r'^nao\b',           # "nao", "nao tem", etc.
            r'^n$',
            r'^no$',
            r'^negativ',
            r'^sem\b',           # "sem febre", "sem tosse"
            r'^nenhum',
            r'^nunca',
            r'^jamais',
            r'^não possui',
            r'^nao possui',
            r'^não apresenta',
            r'^nao apresenta',
            r'^ausente',
        ]
        
        for pattern in padroes_sim:
            if re.search(pattern, texto_minusculo):
                return True
        
        for pattern in padroes_nao:
            if re.search(pattern, texto_minusculo):
                return False
        
        return None
    
    def extrair_comando(self, text: str) -> Optional[str]:
        """
        Identifica comandos especiais do médico
        
        Returns:
            Nome do comando ou None
        """
        texto_minusculo = text.lower().strip()
        
        comandos = {
            'novo_caso': [r'novo.?caso', r'novo.?paciente', r'iniciar', r'começa'],
            'salvar': [r'salvar', r'finalizar', r'encerrar', r'concluir'],
            'cancelar': [r'cancelar', r'descartar', r'apagar'],
            'resumo': [r'resumo', r'status', r'situação', r'situacao'],
            'ajuda': [r'ajuda', r'help', r'comandos', r'menu'],
            'regras': [r'regras', r'critérios', r'criterios'],
        }
        
        for command, patterns in comandos.items():
            for pattern in patterns:
                if re.search(pattern, texto_minusculo):
                    return command
        
        return None
    
    def extrair_id_paciente(self, text: str) -> Optional[str]:
        """
        Extrai ID de paciente da mensagem
        
        Examples:
            "paciente 12345" -> "12345"
            "id: abc123" -> "abc123"
        """
        patterns = [
            r'paciente[:\s]+([a-zA-Z0-9\-]+)',
            r'id[:\s]+([a-zA-Z0-9\-]+)',
            r'prontuário[:\s]+([a-zA-Z0-9\-]+)',
            r'prontuario[:\s]+([a-zA-Z0-9\-]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return match.group(1)
        
        return None
    
    def extrair_tudo(self, text: str) -> Dict:
        """
        Extrai todas as entidades possíveis do texto
        
        Returns:
            Dict com: symptoms, exams, confirmation, command, patient_id
        """
        return {
            'symptoms': self.extrair_sintomas(text),
            'exams': self.extrair_exames(text),
            'confirmation': self.extrair_confirmacao(text),
            'command': self.extrair_comando(text),
            'patient_id': self.extrair_id_paciente(text)
        }
    
    def is_saudacao(self, text: str) -> bool:
        """Verifica se é uma mensagem de saudação"""
        texto_minusculo = text.lower().strip()
        saudacoes = [
            r'^oi$', r'^olá$', r'^ola$', r'^hey$', r'^opa$',
            r'^bom.?dia', r'^boa.?tarde', r'^boa.?noite',
            r'^e.?aí', r'^e.?ai', r'^eae'
        ]
        
        for saudacao in saudacoes:
            if re.search(saudacao, texto_minusculo):
                return True
        return False
    
    # ==================== MULTI-DISEASE METHODS ====================
    
    def extrair_para_todas_doencas(self, text: str) -> Dict:
        """
        Extrai entidades relevantes para TODAS as doenças simultaneamente
        
        Returns:
            Dict com dados agregados:
            {
                'symptoms': {...},  # Todos os sintomas encontrados
                'exams': {...},     # Todos os exames encontrados
                'cough_type': 'seca'|'produtiva'|'cronica'|'ambiguous'|None,
                'requires_clarification': ['tosse_type'] ou [],
                'confidence': {
                    'tuberculose': 0.7,
                    'pneumonia': 0.5,
                    'asma': 0.3
                },
                'command': None,
                'confirmation': None,
                'patient_id': None
            }
        """
        texto_minusculo = text.lower()
        result = {
            'symptoms': {},
            'exams': {},
            'cough_type': None,
            'requires_clarification': [],
            'confidence': {},
            'command': self.extrair_comando(text),
            'confirmation': self.extrair_confirmacao(text),
            'patient_id': self.extrair_id_paciente(text)
        }
        
        # Extrair todos os sintomas de todas as doenças
        for symptom_id, symptom in self.todos_sintomas.items():
            if symptom.corresponde(text):
                # Caso especial: tosse
                if 'tosse' in symptom_id:
                    cough_type = self._detect_cough_type(texto_minusculo)
                    result['cough_type'] = cough_type
                    
                    if cough_type == 'ambiguous':
                        result['requires_clarification'].append('tosse_type')
                    
                    # Adicionar ao sintoma apropriado
                    if cough_type == 'seca':
                        result['symptoms']['tosse_seca'] = 'presente'
                    elif cough_type == 'produtiva':
                        result['symptoms']['tosse_produtiva'] = 'presente'
                    elif cough_type == 'cronica':
                        duration_weeks = self._extrair_duracao(texto_minusculo)
                        if duration_weeks:
                            result['symptoms']['tosse_cronica'] = f"{duration_weeks} semanas"
                        else:
                            result['symptoms']['tosse_cronica'] = 'presente'
                    elif symptom_id in ['tosse_cronica', 'tosse_seca', 'tosse_produtiva']:
                        # Tosse genérica - adicionar mas marcar ambiguidade
                        result['symptoms'][symptom_id] = 'presente'
                else:
                    # Outros sintomas
                    if symptom_id == 'febre' or symptom_id == 'febre_alta':
                        # Verificar intensidade da febre
                        if any(term in texto_minusculo for term in ['alta', '38', '39', '40', 'febrão']):
                            result['symptoms']['febre_alta'] = 'presente'
                        result['symptoms']['febre'] = 'presente'
                    else:
                        result['symptoms'][symptom_id] = 'presente'
                
                logger.info(f"[Multi-Disease] Extracted symptom: {symptom_id}")
        
        # Extrair todos os exames de todas as doenças
        for exam_id, exam in self.todos_exames.items():
            if exam.corresponde(text):
                if exam.tipo.value == 'imagem':
                    exam_result = self._extrair_resultado_imagem(texto_minusculo)
                else:
                    exam_result = self._extrair_resultado_laboratorio(texto_minusculo)
                
                result['exams'][exam_id] = exam_result
                logger.info(f"[Multi-Disease] Extracted exam: {exam_id} = {exam_result}")
        
        # Calcular confiança por doença baseado em sintomas encontrados
        result['confidence'] = self._calculate_disease_confidence(result['symptoms'])
        
        return result
    
    def _detect_cough_type(self, text: str) -> str:
        """
        Detecta tipo de tosse (híbrido: automático + pode precisar clarificação)
        
        Returns:
            'seca' | 'produtiva' | 'cronica' | 'ambiguous' | None
        """
        tipos_detectados = []
        
        for cough_type, patterns in self.tipos_tosse.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    tipos_detectados.append(cough_type)
                    break
        
        if not tipos_detectados:
            # Tosse mencionada mas tipo não claro
            if 'tosse' in text or 'toss' in text:
                return 'ambiguous'
            return None
        
        if len(tipos_detectados) == 1:
            logger.info(f"[Cough Detection] Type: {tipos_detectados[0]}")
            return tipos_detectados[0]
        
        # Múltiplos tipos detectados - priorizar especificidade
        if 'produtiva' in tipos_detectados:
            return 'produtiva'
        elif 'seca' in tipos_detectados:
            return 'seca'
        elif 'cronica' in tipos_detectados:
            return 'cronica'
        
        return 'ambiguous'
    
    def _calculate_disease_confidence(self, symptoms: Dict[str, str]) -> Dict[str, float]:
        """
        Calcula confiança inicial de cada doença baseado em sintomas distintivos
        
        Returns:
            Dict com score de confiança (0.0-1.0) para cada doença
        """
        confianca = {
            'tuberculose': 0.0,
            'pneumonia': 0.0,
            'asma': 0.0
        }
        
        # Sintomas específicos de TB
        if 'sudorese_noturna' in symptoms:
            confianca['tuberculose'] += 0.4  # Muito específico
        if 'perda_peso' in symptoms:
            confianca['tuberculose'] += 0.2
        if 'tosse_cronica' in symptoms:
            confianca['tuberculose'] += 0.2
        if 'febre' in symptoms:
            confianca['tuberculose'] += 0.1
        
        # Sintomas específicos de Pneumonia
        if 'febre_alta' in symptoms:
            confianca['pneumonia'] += 0.3
        if 'tosse_produtiva' in symptoms:
            confianca['pneumonia'] += 0.3
        if 'dor_toracica' in symptoms:
            confianca['pneumonia'] += 0.2
        if 'dispneia' in symptoms:
            confianca['pneumonia'] += 0.1
        if 'mal_estar' in symptoms:
            confianca['pneumonia'] += 0.1
        
        # Sintomas específicos de Asma
        if 'chiado' in symptoms:
            confianca['asma'] += 0.5  # MUITO específico
        if 'tosse_seca' in symptoms:
            confianca['asma'] += 0.2
        if 'dispneia_recorrente' in symptoms:
            confianca['asma'] += 0.2
        if 'desencadeantes' in symptoms:
            confianca['asma'] += 0.1
        
        # Normalizar para não ultrapassar 1.0
        for disease in confianca:
            confianca[disease] = min(confianca[disease], 1.0)
        
        return confianca
    
    def generate_clarification_question(self, clarification_type: str) -> str:
        """
        Gera pergunta de clarificação para sintomas ambíguos
        
        Args:
            clarification_type: 'tosse_type', 'febre_intensity', etc.
        
        Returns:
            String com a pergunta formatada
        """
        if clarification_type == 'tosse_type':
            return (
                "🤔 CLARIFICAÇÃO NECESSÁRIA\n\n"
                "Como é a tosse do paciente?\n\n"
                "1️⃣ Seca (sem catarro)\n"
                "2️⃣ Produtiva (com catarro amarelo/verde)\n"
                "3️⃣ Crônica (há mais de 3 semanas)\n\n"
                "Responda com o número."
            )
        
        return "Por favor, forneça mais detalhes sobre os sintomas."
    
    def process_clarification_response(self, response: str, clarification_type: str) -> Optional[str]:
        """
        Processa resposta do médico a pergunta de clarificação
        
        Args:
            response: Resposta do médico (ex: "1", "2", "3" ou texto)
            clarification_type: Tipo de clarificação
        
        Returns:
            Valor processado ou None se inválido
        """
        response_lower = response.strip().lower()
        
        if clarification_type == 'tosse_type':
            # Processar resposta numérica
            if '1' in response_lower or 'seca' in response_lower:
                return 'seca'
            elif '2' in response_lower or 'produtiva' in response_lower or 'catarro' in response_lower:
                return 'produtiva'
            elif '3' in response_lower or 'crônica' in response_lower or 'cronica' in response_lower:
                return 'cronica'
        
        return None
