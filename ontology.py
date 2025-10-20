"""
Ontologia Médica para Diagnóstico de Tuberculose Pulmonar
Define sintomas, exames, doenças e regras de diagnóstico
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum


class SymptomCategory(Enum):
    """Categorias de sintomas"""
    RESPIRATORY = "respiratorio"
    SYSTEMIC = "sistemico"
    CONSTITUTIONAL = "constitucional"


class ExamType(Enum):
    """Tipos de exames"""
    IMAGE = "imagem"
    LABORATORY = "laboratorial"
    CLINICAL = "clinico"


@dataclass
class Symptom:
    """Definição de um sintoma"""
    id: str
    name: str
    category: SymptomCategory
    synonyms: List[str]
    description: str = ""
    
    def matches(self, text: str) -> bool:
        """Verifica se o texto contém o sintoma ou sinônimos"""
        text_lower = text.lower()
        return (
            self.name.lower() in text_lower or
            any(syn.lower() in text_lower for syn in self.synonyms)
        )


@dataclass
class Exam:
    """Definição de um exame"""
    id: str
    name: str
    type: ExamType
    synonyms: List[str]
    description: str = ""
    
    def matches(self, text: str) -> bool:
        """Verifica se o texto contém o exame ou sinônimos"""
        text_lower = text.lower()
        return (
            self.name.lower() in text_lower or
            any(syn.lower() in text_lower for syn in self.synonyms)
        )


@dataclass
class Disease:
    """Definição de uma doença"""
    id: str
    name: str
    icd_code: str
    description: str = ""


@dataclass
class Rule:
    """Definição de uma regra de diagnóstico"""
    id: str
    name: str
    conditions: Dict[str, bool]
    probability: float
    disease_id: str
    requires_all: bool = True
    description: str = ""


# ==================== SINTOMAS DA TB ====================

TB_SYMPTOMS = {
    'tosse_cronica': Symptom(
        id='tosse_cronica',
        name='Tosse crônica',
        category=SymptomCategory.RESPIRATORY,
        synonyms=['tosse', 'tossindo', 'tussis', 'tosse seca', 'tosse produtiva'],
        description='Tosse persistente por mais de 3 semanas'
    ),
    'febre': Symptom(
        id='febre',
        name='Febre diária',
        category=SymptomCategory.SYSTEMIC,
        synonyms=['febre', 'febril', 'temperatura', 'hipertermia', 'febricitante'],
        description='Febre diária, geralmente vespertina'
    ),
    'perda_peso': Symptom(
        id='perda_peso',
        name='Perda de peso',
        category=SymptomCategory.CONSTITUTIONAL,
        synonyms=['emagrecimento', 'perda de peso', 'perda peso', 'emagreceu', 'perdeu peso', 'emagrecer', 'emagrecimento'],
        description='Emagrecimento não intencional'
    ),
    'sudorese_noturna': Symptom(
        id='sudorese_noturna',
        name='Sudorese noturna',
        category=SymptomCategory.CONSTITUTIONAL,
        synonyms=['sudorese', 'suor noturno', 'suor à noite', 'transpira muito', 'sudorese noturna', 'suor', 'suando', 'transpirando'],
        description='Transpiração excessiva durante a noite'
    )
}


# ==================== EXAMES ====================

TB_EXAMS = {
    # Exames de Imagem
    'raio_x_torax': Exam(
        id='raio_x_torax',
        name='Raio-X de tórax',
        type=ExamType.IMAGE,
        synonyms=['raio-x', 'rx', 'radiografia', 'rx tórax', 'raio x'],
        description='Radiografia de tórax'
    ),
    'tomografia_torax': Exam(
        id='tomografia_torax',
        name='Tomografia de tórax',
        type=ExamType.IMAGE,
        synonyms=['tomografia', 'tc', 'tac', 'tc tórax', 'tomografia computadorizada'],
        description='Tomografia computadorizada de tórax'
    ),
    
    # Exames Laboratoriais
    'igra': Exam(
        id='igra',
        name='IGRA',
        type=ExamType.LABORATORY,
        synonyms=['igra', 'quantiferon', 'interferon-gamma'],
        description='Interferon-Gamma Release Assay'
    ),
    'ppd': Exam(
        id='ppd',
        name='PPD',
        type=ExamType.LABORATORY,
        synonyms=['ppd', 'tuberculina', 'mantoux', 'prova tuberculínica'],
        description='Teste cutâneo de tuberculina (PPD)'
    ),
    'baciloscopia': Exam(
        id='baciloscopia',
        name='Baciloscopia de escarro',
        type=ExamType.LABORATORY,
        synonyms=['baciloscopia', 'baar', 'ziehl', 'escarro', 'bacilo'],
        description='Pesquisa de BAAR no escarro'
    ),
    'cultura_escarro': Exam(
        id='cultura_escarro',
        name='Cultura de escarro',
        type=ExamType.LABORATORY,
        synonyms=['cultura', 'cultura de escarro', 'cultura bk', 'cultura para bk'],
        description='Cultura para Mycobacterium tuberculosis'
    )
}


# ==================== DOENÇAS ====================

DISEASES = {
    'tuberculose_pulmonar': Disease(
        id='tuberculose_pulmonar',
        name='Tuberculose Pulmonar',
        icd_code='A15.0',
        description='Tuberculose do pulmão confirmada por exame bacteriológico e histológico'
    )
}


# ==================== REGRAS DE DIAGNÓSTICO ====================

TB_RULES = {
    'R1': Rule(
        id='R1',
        name='Sintomas Clínicos',
        conditions={
            'tosse_mais_3_semanas': True,
            'febre_diaria': True,
            'perda_peso': True,
            'sudorese_noturna': True
        },
        probability=0.30,
        disease_id='tuberculose_pulmonar',
        requires_all=True,
        description='Sintomas clínicos clássicos de TB: tosse > 3 semanas, febre, perda de peso e sudorese noturna'
    ),
    
    'R2': Rule(
        id='R2',
        name='Exames de Imagem Sugestivos',
        conditions={
            'raio_x_alterado': True,  # condensação ou derrame
            'tc_alterada': True
        },
        probability=0.40,
        disease_id='tuberculose_pulmonar',
        requires_all=False,  # Pelo menos um
        description='Alterações radiológicas sugestivas de TB em Raio-X ou TC de tórax'
    ),
    
    'R3': Rule(
        id='R3',
        name='IGRA Positivo',
        conditions={
            'igra_positivo': True
        },
        probability=0.40,
        disease_id='tuberculose_pulmonar',
        requires_all=True,
        description='Teste IGRA positivo indicando infecção por TB'
    ),
    
    'R4': Rule(
        id='R4',
        name='PPD Positivo',
        conditions={
            'ppd_positivo': True
        },
        probability=0.40,
        disease_id='tuberculose_pulmonar',
        requires_all=True,
        description='Teste PPD positivo (> 5-10mm dependendo do contexto)'
    ),
    
    'R5': Rule(
        id='R5',
        name='Exame Confirmatório',
        conditions={
            'baciloscopia_positiva': True,
            'cultura_positiva': True
        },
        probability=0.80,
        disease_id='tuberculose_pulmonar',
        requires_all=False,  # Pelo menos um
        description='Confirmação bacteriológica: baciloscopia ou cultura positiva'
    )
}


# ==================== COMBINAÇÕES ESPECIAIS ====================

SPECIAL_COMBINATIONS = {
    frozenset(['R1', 'R2']): 0.70,
    frozenset(['R1', 'R3']): 0.70,
    frozenset(['R1', 'R4']): 0.70,
    frozenset(['R1', 'R5']): 0.95
}


# ==================== ESTADOS DA SESSÃO ====================

class SessionState(Enum):
    """Estados possíveis de uma sessão de diagnóstico"""
    INICIO = "inicio"
    COLETANDO_SINTOMAS = "coletando_sintomas"
    COLETANDO_EXAMES_IMAGEM = "coletando_exames_imagem"
    COLETANDO_EXAMES_LAB = "coletando_exames_lab"
    CALCULANDO = "calculando"
    APRESENTANDO_RESULTADO = "apresentando_resultado"
    FINALIZANDO = "finalizando"


# ==================== FUNÇÕES AUXILIARES ====================

def get_symptom_by_text(text: str) -> Optional[Symptom]:
    """Encontra um sintoma baseado no texto"""
    for symptom in TB_SYMPTOMS.values():
        if symptom.matches(text):
            return symptom
    return None


def get_exam_by_text(text: str) -> Optional[Exam]:
    """Encontra um exame baseado no texto"""
    for exam in TB_EXAMS.values():
        if exam.matches(text):
            return exam
    return None


def get_all_symptoms() -> List[Symptom]:
    """Retorna lista de todos os sintomas"""
    return list(TB_SYMPTOMS.values())


def get_all_exams() -> List[Exam]:
    """Retorna lista de todos os exames"""
    return list(TB_EXAMS.values())


def get_image_exams() -> List[Exam]:
    """Retorna apenas exames de imagem"""
    return [exam for exam in TB_EXAMS.values() if exam.type == ExamType.IMAGE]


def get_lab_exams() -> List[Exam]:
    """Retorna apenas exames laboratoriais"""
    return [exam for exam in TB_EXAMS.values() if exam.type == ExamType.LABORATORY]
