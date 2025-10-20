"""
Entity Extractor - Extrai sintomas e exames das mensagens do médico
Usa regex e pattern matching para identificar entidades médicas
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from ontology import TB_SYMPTOMS, TB_EXAMS, get_symptom_by_text, get_exam_by_text

logger = logging.getLogger(__name__)


class EntityExtractor:
    """Extrai entidades médicas de texto em português"""
    
    def __init__(self):
        # Padrões para identificar duração de tosse
        self.duration_patterns = [
            r'(\d+)\s*(semana|semanas)',
            r'(\d+)\s*(mês|meses|mes)',
            r'(\d+)\s*(dia|dias)',
            r'há\s*(\d+)\s*(semana|semanas|mês|meses|mes|dia|dias)',
            r'(\d+)\s*sem',  # abreviação
        ]
        
        # Padrões para resultados positivos/negativos
        self.positive_patterns = [
            r'positiv',
            r'\+',
            r'reagente',
            r'detectado',
            r'presente',
        ]
        
        self.negative_patterns = [
            r'negativ',
            r'\-',
            r'não.?reagente',
            r'não.?detectado',
            r'ausente',
        ]
        
        # Padrões para achados radiológicos
        self.image_findings = {
            'condensacao': [r'condensação', r'condensacao', r'infiltrad', r'opacidade'],
            'derrame': [r'derrame.*pleural', r'efusão.*pleural'],
            'cavitacao': [r'cavitação', r'cavitacao', r'caverna'],
            'normal': [r'normal', r'sem.?alterações', r'sem.?alteracao']
        }
    
    def extract_symptoms(self, text: str) -> Dict[str, str]:
        """
        Extrai sintomas do texto
        
        Returns:
            Dict com sintomas encontrados e seus valores
        """
        text_lower = text.lower()
        found_symptoms = {}
        
        # Verificar cada sintoma da ontologia
        for symptom_id, symptom in TB_SYMPTOMS.items():
            if symptom.matches(text):
                # Caso especial: tosse com duração
                if symptom_id == 'tosse_cronica':
                    duration_weeks = self._extract_duration(text_lower)
                    if duration_weeks is not None:
                        found_symptoms[symptom_id] = f"{duration_weeks} semanas"
                        logger.info(f"Extracted: tosse há {duration_weeks} semanas")
                    else:
                        found_symptoms[symptom_id] = "presente"
                        logger.info(f"Extracted: tosse (duração não especificada)")
                else:
                    # Outros sintomas: apenas marcar como presente
                    found_symptoms[symptom_id] = "presente"
                    logger.info(f"Extracted symptom: {symptom_id}")
        
        return found_symptoms
    
    def extract_exams(self, text: str) -> Dict[str, str]:
        """
        Extrai exames e seus resultados do texto
        
        Returns:
            Dict com exames encontrados e seus resultados
        """
        text_lower = text.lower()
        found_exams = {}
        
        # Verificar cada exame da ontologia
        for exam_id, exam in TB_EXAMS.items():
            if exam.matches(text):
                # Determinar resultado do exame
                if exam.type.value == 'imagem':
                    result = self._extract_image_result(text_lower)
                else:
                    result = self._extract_lab_result(text_lower)
                
                found_exams[exam_id] = result
                logger.info(f"Extracted exam: {exam_id} = {result}")
        
        return found_exams
    
    def _extract_duration(self, text: str) -> Optional[int]:
        """
        Extrai duração em semanas da tosse
        
        Returns:
            Duração em semanas ou None
        """
        for pattern in self.duration_patterns:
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
    
    def _extract_lab_result(self, text: str) -> str:
        """
        Extrai resultado de exame laboratorial (positivo/negativo)
        """
        # Verificar padrões positivos
        for pattern in self.positive_patterns:
            if re.search(pattern, text):
                return 'positivo'
        
        # Verificar padrões negativos
        for pattern in self.negative_patterns:
            if re.search(pattern, text):
                return 'negativo'
        
        # Padrão: se menciona o exame sem resultado, assumir que o médico irá informar
        return 'realizado'
    
    def _extract_image_result(self, text: str) -> str:
        """
        Extrai achados de exame de imagem
        """
        findings = []
        
        for finding_type, patterns in self.image_findings.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    findings.append(finding_type)
                    break
        
        if 'normal' in findings:
            return 'normal'
        elif findings:
            return ', '.join(findings)
        else:
            return 'realizado'
    
    def extract_confirmation(self, text: str) -> Optional[bool]:
        """
        Identifica confirmação (sim/não) em mensagens
        
        Returns:
            True (sim), False (não), ou None (inconclusivo)
        """
        text_lower = text.lower().strip()
        
        # Padrões afirmativos
        yes_patterns = [
            r'^sim$',
            r'^s$',
            r'^yes$',
            r'^afirmativo',
            r'^confirmo',
            r'^correto',
            r'^isso mesmo',
            r'^exato',
        ]
        
        # Padrões negativos
        no_patterns = [
            r'^não$',
            r'^nao$',
            r'^n$',
            r'^no$',
            r'^negativo',
            r'^não tem',
            r'^nao tem',
        ]
        
        for pattern in yes_patterns:
            if re.search(pattern, text_lower):
                return True
        
        for pattern in no_patterns:
            if re.search(pattern, text_lower):
                return False
        
        return None
    
    def extract_command(self, text: str) -> Optional[str]:
        """
        Identifica comandos especiais do médico
        
        Returns:
            Nome do comando ou None
        """
        text_lower = text.lower().strip()
        
        commands = {
            'novo_caso': [r'novo.?caso', r'novo.?paciente', r'iniciar', r'começa'],
            'salvar': [r'salvar', r'finalizar', r'encerrar', r'concluir'],
            'cancelar': [r'cancelar', r'descartar', r'apagar'],
            'resumo': [r'resumo', r'status', r'situação', r'situacao'],
            'ajuda': [r'ajuda', r'help', r'comandos', r'menu'],
            'regras': [r'regras', r'critérios', r'criterios'],
        }
        
        for command, patterns in commands.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return command
        
        return None
    
    def extract_patient_id(self, text: str) -> Optional[str]:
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
    
    def extract_all(self, text: str) -> Dict:
        """
        Extrai todas as entidades possíveis do texto
        
        Returns:
            Dict com: symptoms, exams, confirmation, command, patient_id
        """
        return {
            'symptoms': self.extract_symptoms(text),
            'exams': self.extract_exams(text),
            'confirmation': self.extract_confirmation(text),
            'command': self.extract_command(text),
            'patient_id': self.extract_patient_id(text)
        }
    
    def is_greeting(self, text: str) -> bool:
        """Verifica se é uma mensagem de saudação"""
        text_lower = text.lower().strip()
        greetings = [
            r'^oi$', r'^olá$', r'^ola$', r'^hey$', r'^opa$',
            r'^bom.?dia', r'^boa.?tarde', r'^boa.?noite',
            r'^e.?aí', r'^e.?ai', r'^eae'
        ]
        
        for greeting in greetings:
            if re.search(greeting, text_lower):
                return True
        return False
