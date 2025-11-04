"""
Ontologia Médica para Diagnóstico de Tuberculose Pulmonar
Define sintomas, exames, doenças e regras de diagnóstico
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum


class CategoriaSintoma(Enum):
    """Categorias de sintomas"""
    RESPIRATORY = "respiratorio"
    SYSTEMIC = "sistemico"
    CONSTITUTIONAL = "constitucional"


class TipoExame(Enum):
    """Tipos de exames"""
    IMAGE = "imagem"
    LABORATORY = "laboratorial"
    CLINICAL = "clinico"


@dataclass
class Sintoma:
    """Definição de um sintoma"""
    id: str
    name: str
    category: CategoriaSintoma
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
class Exame:
    """Definição de um exame"""
    id: str
    name: str
    type: TipoExame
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
class Doenca:
    """Definição de uma doença"""
    id: str
    name: str
    icd_code: str
    description: str = ""


@dataclass
class Regra:
    """Definição de uma regra de diagnóstico"""
    id: str
    name: str
    conditions: Dict[str, bool]
    probability: float
    disease_id: str
    requires_all: bool = True
    description: str = ""


# ==================== SINTOMAS ====================

# Sintomas de Tuberculose
TB_SYMPTOMS = {
    'tosse_cronica': Sintoma(
        id='tosse_cronica',
        name='Tosse crônica',
        category=CategoriaSintoma.RESPIRATORY,
        synonyms=['tosse', 'tossindo', 'tussis', 'tosse seca', 'tosse produtiva'],
        description='Tosse persistente por mais de 3 semanas'
    ),
    'febre': Sintoma(
        id='febre',
        name='Febre diária',
        category=CategoriaSintoma.SYSTEMIC,
        synonyms=['febre', 'febril', 'temperatura', 'hipertermia', 'febricitante'],
        description='Febre diária, geralmente vespertina'
    ),
    'perda_peso': Sintoma(
        id='perda_peso',
        name='Perda de peso',
        category=CategoriaSintoma.CONSTITUTIONAL,
        synonyms=['emagrecimento', 'perda de peso', 'perda peso', 'emagreceu', 'perdeu peso', 'emagrecer', 'emagrecimento'],
        description='Emagrecimento não intencional'
    ),
    'sudorese_noturna': Sintoma(
        id='sudorese_noturna',
        name='Sudorese noturna',
        category=CategoriaSintoma.CONSTITUTIONAL,
        synonyms=['sudorese', 'suor noturno', 'suor à noite', 'transpira muito', 'sudorese noturna', 'suor', 'suando', 'transpirando'],
        description='Transpiração excessiva durante a noite'
    )
}

# Sintomas de Pneumonia
PNEUMONIA_SYMPTOMS = {
    'febre_alta': Sintoma(
        id='febre_alta',
        name='Febre alta (≥38°C)',
        category=CategoriaSintoma.SYSTEMIC,
        synonyms=['febre alta', 'febre acima de 38', 'febre 39', 'febre 40', 'febril', 
                  'febre elevada', 'temperatura alta', 'hipertermia', 'febrão', 'febre intensa'],
        description='Febre ≥38°C de início agudo'
    ),
    'tosse_produtiva': Sintoma(
        id='tosse_produtiva',
        name='Tosse produtiva',
        category=CategoriaSintoma.RESPIRATORY,
        synonyms=['tosse produtiva', 'tosse com catarro', 'tosse com expectoração',
                  'tosse com secreção', 'catarro', 'escarro', 'expectoração',
                  'tosse úmida', 'tosse com fleuma', 'tossindo catarro',
                  'catarro amarelo', 'catarro verde', 'catarro purulento',
                  'escarro purulento', 'secreção amarelada', 'catarro espesso'],
        description='Tosse com expectoração purulenta'
    ),
    'dor_toracica': Sintoma(
        id='dor_toracica',
        name='Dor torácica',
        category=CategoriaSintoma.RESPIRATORY,
        synonyms=['dor torácica', 'dor no peito', 'dor toracica', 'dor ao respirar',
                  'dor pleurítica', 'dor ao inspirar', 'aperto no peito',
                  'pontada no peito', 'fisgada no peito', 'dor ao tossir',
                  'dor no tórax', 'dor lateral do peito'],
        description='Dor torácica tipo pleurítica'
    ),
    'dispneia': Sintoma(
        id='dispneia',
        name='Falta de ar',
        category=CategoriaSintoma.RESPIRATORY,
        synonyms=['dispneia', 'falta de ar', 'dispneia aos esforços',
                  'cansaço', 'canseira', 'fôlego curto', 'dificuldade para respirar',
                  'respiração difícil', 'fica sem ar', 'ofegante',
                  'ar curto', 'respiração curta', 'sem fôlego'],
        description='Dispneia de início agudo'
    ),
    'mal_estar': Sintoma(
        id='mal_estar',
        name='Mal-estar geral',
        category=CategoriaSintoma.CONSTITUTIONAL,
        synonyms=['mal-estar', 'mal estar', 'indisposição', 'prostração',
                  'fraqueza', 'abatido', 'derrubado', 'mole', 'sem energia',
                  'cansado', 'fadiga', 'astenia', 'indisposto', 'quebrado'],
        description='Mal-estar geral e prostração'
    )
}

# Sintomas de Asma
ASMA_SYMPTOMS = {
    'dispneia_recorrente': Sintoma(
        id='dispneia_recorrente',
        name='Dispneia recorrente',
        category=CategoriaSintoma.RESPIRATORY,
        synonyms=['dispneia recorrente', 'crises de falta de ar', 'episódios de dispneia',
                  'falta de ar às vezes', 'crise asmática', 'crise de asma', 'falta de ar repetida'],
        description='Episódios recorrentes de falta de ar'
    ),
    'chiado': Sintoma(
        id='chiado',
        name='Chiado no peito (sibilos)',
        category=CategoriaSintoma.RESPIRATORY,
        synonyms=['chiado', 'chiado no peito', 'sibilância', 'sibilos',
                  'sibilo', 'piado', 'chia ao respirar', 'peito chiando',
                  'apito no peito', 'miado', 'ronco no peito',
                  'chiado ao expirar', 'som de apito', 'peito piando'],
        description='Sibilância audível - MUITO ESPECÍFICO DE ASMA'
    ),
    'tosse_seca': Sintoma(
        id='tosse_seca',
        name='Tosse seca',
        category=CategoriaSintoma.RESPIRATORY,
        synonyms=['tosse seca', 'tosse sem catarro', 'tosse improdutiva',
                  'tosse irritativa', 'tosse noturna', 'tosse pela manhã',
                  'tosse ao dormir', 'tosse que acorda', 'tosse de madrugada',
                  'tosse à noite', 'tosse matinal'],
        description='Tosse seca, especialmente noturna/matinal'
    ),
    'desencadeantes': Sintoma(
        id='desencadeantes',
        name='Desencadeantes identificados',
        category=CategoriaSintoma.SYSTEMIC,
        synonyms=['após exercício', 'ao correr', 'ao fazer esporte', 'atividade física',
                  'poeira', 'pó', 'ácaro', 'mofo', 'pelo de animal',
                  'fumaça', 'cigarro', 'cheiro forte', 'perfume',
                  'frio', 'tempo frio', 'ar frio', 'ar condicionado'],
        description='Sintomas desencadeados por alérgenos, exercício ou irritantes'
    )
}


# ==================== EXAMES ====================

TB_EXAMS = {
    # Exames de Imagem
    'raio_x_torax': Exame(
        id='raio_x_torax',
        name='Raio-X de tórax',
        type=TipoExame.IMAGE,
        synonyms=['raio-x', 'rx', 'radiografia', 'rx tórax', 'raio x'],
        description='Radiografia de tórax'
    ),
    'tomografia_torax': Exame(
        id='tomografia_torax',
        name='Tomografia de tórax',
        type=TipoExame.IMAGE,
        synonyms=['tomografia', 'tc', 'tac', 'tc tórax', 'tomografia computadorizada'],
        description='Tomografia computadorizada de tórax'
    ),
    
    # Exames Laboratoriais
    'igra': Exame(
        id='igra',
        name='IGRA',
        type=TipoExame.LABORATORY,
        synonyms=['igra', 'quantiferon', 'interferon-gamma'],
        description='Interferon-Gamma Release Assay'
    ),
    'ppd': Exame(
        id='ppd',
        name='PPD',
        type=TipoExame.LABORATORY,
        synonyms=['ppd', 'tuberculina', 'mantoux', 'prova tuberculínica'],
        description='Teste cutâneo de tuberculina (PPD)'
    ),
    'baciloscopia': Exame(
        id='baciloscopia',
        name='Baciloscopia de escarro',
        type=TipoExame.LABORATORY,
        synonyms=['baciloscopia', 'baar', 'ziehl', 'escarro', 'bacilo'],
        description='Pesquisa de BAAR no escarro'
    ),
    'cultura_escarro': Exame(
        id='cultura_escarro',
        name='Cultura de escarro',
        type=TipoExame.LABORATORY,
        synonyms=['cultura', 'cultura de escarro', 'cultura bk', 'cultura para bk'],
        description='Cultura para Mycobacterium tuberculosis'
    )
}

# Exames de Pneumonia
PNEUMONIA_EXAMS = {
    'raio_x_torax': Exame(
        id='raio_x_torax',
        name='Raio-X de tórax',
        type=TipoExame.IMAGE,
        synonyms=['raio-x', 'rx', 'radiografia', 'rx tórax', 'raio x'],
        description='Radiografia de tórax'
    ),
    'hemograma': Exame(
        id='hemograma',
        name='Hemograma',
        type=TipoExame.LABORATORY,
        synonyms=['hemograma', 'hemograma completo', 'hemo', 'exame de sangue',
                  'leucocitose', 'leucócitos', 'desvio esquerda', 'desvio à esquerda'],
        description='Hemograma com leucocitose e desvio à esquerda'
    ),
    'pcr': Exame(
        id='pcr',
        name='PCR',
        type=TipoExame.LABORATORY,
        synonyms=['pcr', 'proteína c reativa', 'proteina c reativa',
                  'pcr elevado', 'pcr alto', 'pcr aumentado'],
        description='Proteína C Reativa'
    ),
    'procalcitonina': Exame(
        id='procalcitonina',
        name='Procalcitonina',
        type=TipoExame.LABORATORY,
        synonyms=['procalcitonina', 'pct', 'procalcitonina elevada',
                  'procalcitonina alta', 'procalcitonina aumentada'],
        description='Procalcitonina sérica'
    ),
    'cultura_escarro': Exame(
        id='cultura_escarro',
        name='Cultura de escarro',
        type=TipoExame.LABORATORY,
        synonyms=['cultura', 'cultura de escarro', 'cultura escarro',
                  'escarro cultura', 'bacterioscopia', 'pneumococo', 'streptococcus',
                  'haemophilus', 'staphylococcus', 'klebsiella'],
        description='Cultura de escarro para bactérias'
    )
}

# Exames de Asma
ASMA_EXAMS = {
    'espirometria': Exame(
        id='espirometria',
        name='Espirometria',
        type=TipoExame.CLINICAL,
        synonyms=['espirometria', 'prova de função pulmonar', 'pfp',
                  'teste de sopro', 'exame do pulmão', 'teste pulmonar',
                  'vef1', 'vef 1', 'reversibilidade', 'broncodilatador'],
        description='Espirometria com prova broncodilatadora'
    ),
    'broncoprovocacao': Exame(
        id='broncoprovocacao',
        name='Teste de broncoprovocação',
        type=TipoExame.CLINICAL,
        synonyms=['broncoprovocação', 'teste de metacolina',
                  'teste de exercício', 'provocação brônquica',
                  'teste de hiperresponsividade', 'metacolina'],
        description='Teste de broncoprovocação'
    ),
    'feno': Exame(
        id='feno',
        name='FeNO',
        type=TipoExame.LABORATORY,
        synonyms=['feno', 'óxido nítrico', 'oxido nitrico exalado',
                  'no exalado', 'feno elevado', 'feno alto'],
        description='Óxido nítrico exalado'
    ),
    'resposta_terapeutica': Exame(
        id='resposta_terapeutica',
        name='Resposta terapêutica',
        type=TipoExame.CLINICAL,
        synonyms=['broncodilatador', 'bd', 'bombinha', 'salbutamol',
                  'melhora com bd', 'respondeu ao bd', 'aliviou com bombinha',
                  'corticoide inalatório', 'budesonida', 'fluticasona',
                  'resposta ao tratamento', 'melhorou com remédio'],
        description='Resposta a broncodilatador ou corticoide inalatório'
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

# Regras de Pneumonia
PNEUMONIA_RULES = {
    'R1': Rule(
        id='R1',
        name='Sintomas Clínicos',
        conditions={
            'febre_alta': True,
            'tosse_produtiva': True,
            'dor_toracica': True,
            'dispneia': True,
            'mal_estar': True
        },
        probability=0.30,
        disease_id='pneumonia',
        requires_all=True,
        description='Sintomas clínicos de pneumonia: febre alta, tosse produtiva, dor torácica, dispneia e mal-estar'
    ),
    'R2': Rule(
        id='R2',
        name='Exames de Imagem Sugestivos',
        conditions={
            'raio_x_consolidacao': True,
            'raio_x_infiltrado': True,
            'raio_x_broncograma': True,
            'raio_x_derrame': True
        },
        probability=0.40,
        disease_id='pneumonia',
        requires_all=False,
        description='Raio-X com consolidação alveolar, infiltrado lobar, broncograma aéreo ou derrame pleural'
    ),
    'R3': Rule(
        id='R3',
        name='Hemograma Alterado',
        conditions={
            'leucocitose': True,
            'desvio_esquerda': True
        },
        probability=0.40,
        disease_id='pneumonia',
        requires_all=True,
        description='Hemograma com leucocitose (>10.000/mm³) e desvio à esquerda'
    ),
    'R4': Rule(
        id='R4',
        name='Marcadores Inflamatórios Elevados',
        conditions={
            'pcr_elevado': True,
            'procalcitonina_elevada': True
        },
        probability=0.40,
        disease_id='pneumonia',
        requires_all=False,
        description='PCR e/ou procalcitonina elevadas'
    ),
    'R5': Rule(
        id='R5',
        name='Exame Confirmatório',
        conditions={
            'cultura_positiva': True
        },
        probability=0.80,
        disease_id='pneumonia',
        requires_all=False,
        description='Cultura de escarro positiva para bactéria'
    )
}

# Regras de Asma
ASMA_RULES = {
    'R1': Rule(
        id='R1',
        name='Sintomas Clínicos',
        conditions={
            'dispneia_recorrente': True,
            'chiado': True,
            'tosse_seca': True,
            'desencadeantes': True
        },
        probability=0.30,
        disease_id='asma',
        requires_all=True,
        description='Sintomas clínicos de asma: dispneia recorrente, chiado, tosse seca e desencadeantes'
    ),
    'R2': Rule(
        id='R2',
        name='Espirometria com Reversibilidade',
        conditions={
            'vef1_reduzido': True,
            'reversibilidade_positiva': True
        },
        probability=0.40,
        disease_id='asma',
        requires_all=True,
        description='VEF1 reduzido com reversibilidade ≥12% após broncodilatador'
    ),
    'R3': Rule(
        id='R3',
        name='Teste de Broncoprovocação Positivo',
        conditions={
            'broncoprovocacao_positiva': True
        },
        probability=0.40,
        disease_id='asma',
        requires_all=True,
        description='Hiperresponsividade brônquica demonstrada'
    ),
    'R4': Rule(
        id='R4',
        name='FeNO Elevado',
        conditions={
            'feno_elevado': True
        },
        probability=0.40,
        disease_id='asma',
        requires_all=True,
        description='FeNO >35 ppb indicando inflamação eosinofílica'
    ),
    'R5': Rule(
        id='R5',
        name='Resposta Terapêutica',
        conditions={
            'resposta_bd': True,
            'resposta_corticoide': True
        },
        probability=0.80,
        disease_id='asma',
        requires_all=False,
        description='Melhora significativa com broncodilatador ou corticoide inalatório'
    )
}


# ==================== COMBINAÇÕES ESPECIAIS ====================

# Combinações TB
TB_COMBINATIONS = {
    frozenset(['R1', 'R2']): 0.70,
    frozenset(['R1', 'R3']): 0.70,
    frozenset(['R1', 'R4']): 0.70,
    frozenset(['R1', 'R5']): 0.95
}

# Combinações Pneumonia
# CRITICAL FIX: Incluir TODAS as combinações possíveis, não apenas com R1
PNEUMONIA_COMBINATIONS = {
    # Combinações de 2 regras
    frozenset(['R1', 'R2']): 0.70,
    frozenset(['R1', 'R3']): 0.70,
    frozenset(['R1', 'R4']): 0.70,
    frozenset(['R2', 'R3']): 0.80,  # ✅ Raio-X + Hemograma = 80%
    frozenset(['R2', 'R4']): 0.80,  # Raio-X + PCR/Procalcitonina = 80%
    frozenset(['R3', 'R4']): 0.70,  # Hemograma + PCR = 70%
    
    # Combinações de 3+ regras
    frozenset(['R1', 'R2', 'R3']): 0.90,  # Sintomas + Raio-X + Hemograma = 90%
    frozenset(['R1', 'R2', 'R4']): 0.90,  # Sintomas + Raio-X + PCR = 90%
    frozenset(['R2', 'R3', 'R4']): 0.90,  # Raio-X + Hemograma + PCR = 90%
    frozenset(['R1', 'R2', 'R3', 'R4']): 0.95,  # Quase todas = 95%
    
    # Cultura positiva é confirmatório
    frozenset(['R1', 'R5']): 0.95,
    frozenset(['R2', 'R5']): 0.95,
    frozenset(['R5']): 0.80  # Cultura sozinha já é forte
}

# Combinações Asma
# CRITICAL FIX: Incluir TODAS as combinações possíveis
ASMA_COMBINATIONS = {
    # Combinações de 2 regras
    frozenset(['R1', 'R2']): 0.70,  # Sintomas + Espirometria
    frozenset(['R1', 'R3']): 0.70,  # Sintomas + Broncoprovocação
    frozenset(['R1', 'R4']): 0.70,  # Sintomas + FeNO
    frozenset(['R2', 'R3']): 0.75,  # Espirometria + Broncoprovocação
    frozenset(['R2', 'R4']): 0.70,  # Espirometria + FeNO
    
    # Combinações de 3+ regras
    frozenset(['R1', 'R2', 'R3']): 0.85,  # Sintomas + Espirometria + Broncoprovocação
    frozenset(['R1', 'R2', 'R4']): 0.80,  # Sintomas + Espirometria + FeNO
    frozenset(['R2', 'R3', 'R4']): 0.85,  # Todos os exames
    frozenset(['R1', 'R2', 'R3', 'R4']): 0.90,  # Quase completo
    
    # Resposta terapêutica é confirmatório
    frozenset(['R1', 'R5']): 0.95,
    frozenset(['R2', 'R5']): 0.95,
    frozenset(['R5']): 0.70  # Resposta terapêutica sozinha
}


# ==================== ESTRUTURA MULTI-DOENÇAS ====================

# Estrutura hierárquica unificada para todas as doenças
MULTI_DISEASE_SYSTEM = {
    'tuberculose': {
        'name': 'Tuberculose Pulmonar',
        'short_name': 'TB',
        'emoji': '🦠',
        'icd_code': 'A15.0',
        'symptoms': TB_SYMPTOMS,
        'exams': TB_EXAMS,
        'rules': TB_RULES,
        'combinations': TB_COMBINATIONS,
        'description': 'Tuberculose do pulmão confirmada por exame bacteriológico e histológico'
    },
    'pneumonia': {
        'name': 'Pneumonia Pulmonar',
        'short_name': 'Pneumonia',
        'emoji': '🫁',
        'icd_code': 'J18.9',
        'symptoms': PNEUMONIA_SYMPTOMS,
        'exams': PNEUMONIA_EXAMS,
        'rules': PNEUMONIA_RULES,
        'combinations': PNEUMONIA_COMBINATIONS,
        'description': 'Pneumonia bacteriana confirmada ou provável'
    },
    'asma': {
        'name': 'Asma Pulmonar',
        'short_name': 'Asma',
        'emoji': '🌬️',
        'icd_code': 'J45.9',
        'symptoms': ASMA_SYMPTOMS,
        'exams': ASMA_EXAMS,
        'rules': ASMA_RULES,
        'combinations': ASMA_COMBINATIONS,
        'description': 'Asma brônquica confirmada'
    }
}


# ==================== ESTADOS DA SESSÃO ====================

class EstadoSessao(Enum):
    """Estados possíveis de uma sessão de diagnóstico"""
    INICIO = "inicio"
    COLETANDO_SINTOMAS = "coletando_sintomas"
    COLETANDO_EXAMES_IMAGEM = "coletando_exames_imagem"
    COLETANDO_EXAMES_LAB = "coletando_exames_lab"
    CALCULANDO = "calculando"
    APRESENTANDO_RESULTADO = "apresentando_resultado"
    FINALIZANDO = "finalizando"


# ==================== FUNÇÕES AUXILIARES ====================

def obter_sintoma_por_texto(text: str) -> Optional[Sintoma]:
    """Encontra um sintoma baseado no texto"""
    for symptom in TB_SYMPTOMS.values():
        if symptom.matches(text):
            return symptom
    return None


def obter_exame_por_texto(text: str) -> Optional[Exame]:
    """Encontra um exame baseado no texto"""
    for exam in TB_EXAMS.values():
        if exam.matches(text):
            return exam
    return None


def obter_todos_sintomas() -> List[Sintoma]:
    """Retorna lista de todos os sintomas"""
    return list(TB_SYMPTOMS.values())


def obter_todos_exames() -> List[Exame]:
    """Retorna lista de todos os exames"""
    return list(TB_EXAMS.values())


def obter_exames_imagem() -> List[Exame]:
    """Retorna apenas exames de imagem"""
    return [exam for exam in TB_EXAMS.values() if exam.type == TipoExame.IMAGE]


def obter_exames_laboratorio() -> List[Exame]:
    """Retorna apenas exames laboratoriais"""
    return [exam for exam in TB_EXAMS.values() if exam.type == TipoExame.LABORATORY]
