"""
Ontologia Médica para Diagnóstico de Tuberculose Pulmonar
Define sintomas, exames, doenças e regras de diagnóstico
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum


class CategoriaSintoma(Enum):
    """Categorias de sintomas"""
    RESPIRATORIO = "respiratorio"
    SISTEMICO = "sistemico"
    CONSTITUCIONAL = "constitucional"


class TipoExame(Enum):
    """Tipos de exames"""
    IMAGEM = "imagem"
    LABORATORIAL = "laboratorial"
    CLINICO = "clinico"


@dataclass
class Sintoma:
    """Definição de um sintoma"""
    id: str
    nome: str
    categoria: CategoriaSintoma
    sinonimos: List[str]
    descricao: str = ""
    
    def corresponde(self, texto: str) -> bool:
        """Verifica se o texto contém o sintoma ou sinônimos"""
        texto_minusculo = texto.lower()
        return (
            self.nome.lower() in texto_minusculo or
            any(sin.lower() in texto_minusculo for sin in self.sinonimos)
        )


@dataclass
class Exame:
    """Definição de um exame"""
    id: str
    nome: str
    tipo: TipoExame
    sinonimos: List[str]
    descricao: str = ""
    
    def corresponde(self, texto: str) -> bool:
        """Verifica se o texto contém o exame ou sinônimos"""
        texto_minusculo = texto.lower()
        return (
            self.nome.lower() in texto_minusculo or
            any(sin.lower() in texto_minusculo for sin in self.sinonimos)
        )


@dataclass
class Doenca:
    """Definição de uma doença"""
    id: str
    nome: str
    codigo_cid: str
    descricao: str = ""


@dataclass
class Regra:
    """Definição de uma regra de diagnóstico"""
    id: str
    nome: str
    condicoes: Dict[str, bool]
    probabilidade: float
    id_doenca: str
    requer_todos: bool = True
    descricao: str = ""


# ==================== SINTOMAS ====================

# Sintomas de Tuberculose
TB_SYMPTOMS = {
    'tosse_cronica': Sintoma(
        id='tosse_cronica',
        nome='Tosse crônica',
        categoria=CategoriaSintoma.RESPIRATORIO,
        sinonimos=['tosse', 'tossindo', 'tussis', 'tosse seca', 'tosse produtiva'],
        descricao='Tosse persistente por mais de 3 semanas'
    ),
    'febre': Sintoma(
        id='febre',
        nome='Febre diária',
        categoria=CategoriaSintoma.SISTEMICO,
        sinonimos=['febre', 'febril', 'temperatura', 'hipertermia', 'febricitante'],
        descricao='Febre diária, geralmente vespertina'
    ),
    'perda_peso': Sintoma(
        id='perda_peso',
        nome='Perda de peso',
        categoria=CategoriaSintoma.CONSTITUCIONAL,
        sinonimos=['emagrecimento', 'perda de peso', 'perda peso', 'emagreceu', 'perdeu peso', 'emagrecer', 'emagrecimento'],
        descricao='Emagrecimento não intencional'
    ),
    'sudorese_noturna': Sintoma(
        id='sudorese_noturna',
        nome='Sudorese noturna',
        categoria=CategoriaSintoma.CONSTITUCIONAL,
        sinonimos=['sudorese', 'suor noturno', 'suor à noite', 'transpira muito', 'sudorese noturna', 'suor', 'suando', 'transpirando'],
        descricao='Transpiração excessiva durante a noite'
    )
}

# Sintomas de Pneumonia
PNEUMONIA_SYMPTOMS = {
    'febre_alta': Sintoma(
        id='febre_alta',
        nome='Febre alta (≥38°C)',
        categoria=CategoriaSintoma.SISTEMICO,
        sinonimos=['febre alta', 'febre acima de 38', 'febre 39', 'febre 40', 'febril', 
                  'febre elevada', 'temperatura alta', 'hipertermia', 'febrão', 'febre intensa'],
        descricao='Febre ≥38°C de início agudo'
    ),
    'tosse_produtiva': Sintoma(
        id='tosse_produtiva',
        nome='Tosse produtiva',
        categoria=CategoriaSintoma.RESPIRATORIO,
        sinonimos=['tosse produtiva', 'tosse com catarro', 'tosse com expectoração',
                  'tosse com secreção', 'catarro', 'escarro', 'expectoração',
                  'tosse úmida', 'tosse com fleuma', 'tossindo catarro',
                  'catarro amarelo', 'catarro verde', 'catarro purulento',
                  'escarro purulento', 'secreção amarelada', 'catarro espesso'],
        descricao='Tosse com expectoração purulenta'
    ),
    'dor_toracica': Sintoma(
        id='dor_toracica',
        nome='Dor torácica',
        categoria=CategoriaSintoma.RESPIRATORIO,
        sinonimos=['dor torácica', 'dor no peito', 'dor toracica', 'dor ao respirar',
                  'dor pleurítica', 'dor ao inspirar', 'aperto no peito',
                  'pontada no peito', 'fisgada no peito', 'dor ao tossir',
                  'dor no tórax', 'dor lateral do peito'],
        descricao='Dor torácica tipo pleurítica'
    ),
    'dispneia': Sintoma(
        id='dispneia',
        nome='Falta de ar',
        categoria=CategoriaSintoma.RESPIRATORIO,
        sinonimos=['dispneia', 'falta de ar', 'dispneia aos esforços',
                  'cansaço', 'canseira', 'fôlego curto', 'dificuldade para respirar',
                  'respiração difícil', 'fica sem ar', 'ofegante',
                  'ar curto', 'respiração curta', 'sem fôlego'],
        descricao='Dispneia de início agudo'
    ),
    'mal_estar': Sintoma(
        id='mal_estar',
        nome='Mal-estar geral',
        categoria=CategoriaSintoma.CONSTITUCIONAL,
        sinonimos=['mal-estar', 'mal estar', 'indisposição', 'prostração',
                  'fraqueza', 'abatido', 'derrubado', 'mole', 'sem energia',
                  'cansado', 'fadiga', 'astenia', 'indisposto', 'quebrado'],
        descricao='Mal-estar geral e prostração'
    )
}

# Sintomas de Asma
ASMA_SYMPTOMS = {
    'dispneia_recorrente': Sintoma(
        id='dispneia_recorrente',
        nome='Dispneia recorrente',
        categoria=CategoriaSintoma.RESPIRATORIO,
        sinonimos=['dispneia recorrente', 'crises de falta de ar', 'episódios de dispneia',
                  'falta de ar às vezes', 'crise asmática', 'crise de asma', 'falta de ar repetida'],
        descricao='Episódios recorrentes de falta de ar'
    ),
    'chiado': Sintoma(
        id='chiado',
        nome='Chiado no peito (sibilos)',
        categoria=CategoriaSintoma.RESPIRATORIO,
        sinonimos=['chiado', 'chiado no peito', 'sibilância', 'sibilos',
                  'sibilo', 'piado', 'chia ao respirar', 'peito chiando',
                  'apito no peito', 'miado', 'ronco no peito',
                  'chiado ao expirar', 'som de apito', 'peito piando'],
        descricao='Sibilância audível - MUITO ESPECÍFICO DE ASMA'
    ),
    'tosse_seca': Sintoma(
        id='tosse_seca',
        nome='Tosse seca',
        categoria=CategoriaSintoma.RESPIRATORIO,
        sinonimos=['tosse seca', 'tosse sem catarro', 'tosse improdutiva',
                  'tosse irritativa', 'tosse noturna', 'tosse pela manhã',
                  'tosse ao dormir', 'tosse que acorda', 'tosse de madrugada',
                  'tosse à noite', 'tosse matinal'],
        descricao='Tosse seca, especialmente noturna/matinal'
    ),
    'desencadeantes': Sintoma(
        id='desencadeantes',
        nome='Desencadeantes identificados',
        categoria=CategoriaSintoma.SISTEMICO,
        sinonimos=['após exercício', 'ao correr', 'ao fazer esporte', 'atividade física',
                  'poeira', 'pó', 'ácaro', 'mofo', 'pelo de animal',
                  'fumaça', 'cigarro', 'cheiro forte', 'perfume',
                  'frio', 'tempo frio', 'ar frio', 'ar condicionado'],
        descricao='Sintomas desencadeados por alérgenos, exercício ou irritantes'
    )
}


# ==================== EXAMES ====================

TB_EXAMS = {
    # Exames de Imagem
    'raio_x_torax': Exame(
        id='raio_x_torax',
        nome='Raio-X de tórax',
        tipo=TipoExame.IMAGEM,
        sinonimos=['raio-x', 'rx', 'radiografia', 'rx tórax', 'raio x'],
        descricao='Radiografia de tórax'
    ),
    'tomografia_torax': Exame(
        id='tomografia_torax',
        nome='Tomografia de tórax',
        tipo=TipoExame.IMAGEM,
        sinonimos=['tomografia', 'tc', 'tac', 'tc tórax', 'tomografia computadorizada'],
        descricao='Tomografia computadorizada de tórax'
    ),
    
    # Exames Laboratoriais
    'igra': Exame(
        id='igra',
        nome='IGRA',
        tipo=TipoExame.LABORATORIAL,
        sinonimos=['igra', 'quantiferon', 'interferon-gamma'],
        descricao='Interferon-Gamma Release Assay'
    ),
    'ppd': Exame(
        id='ppd',
        nome='PPD',
        tipo=TipoExame.LABORATORIAL,
        sinonimos=['ppd', 'tuberculina', 'mantoux', 'prova tuberculínica'],
        descricao='Teste cutâneo de tuberculina (PPD)'
    ),
    'baciloscopia': Exame(
        id='baciloscopia',
        nome='Baciloscopia de escarro',
        tipo=TipoExame.LABORATORIAL,
        sinonimos=['baciloscopia', 'baar', 'ziehl', 'escarro', 'bacilo'],
        descricao='Pesquisa de BAAR no escarro'
    ),
    'cultura_escarro': Exame(
        id='cultura_escarro',
        nome='Cultura de escarro',
        tipo=TipoExame.LABORATORIAL,
        sinonimos=['cultura', 'cultura de escarro', 'cultura bk', 'cultura para bk'],
        descricao='Cultura para Mycobacterium tuberculosis'
    )
}

# Exames de Pneumonia
PNEUMONIA_EXAMS = {
    'raio_x_torax': Exame(
        id='raio_x_torax',
        nome='Raio-X de tórax',
        tipo=TipoExame.IMAGEM,
        sinonimos=['raio-x', 'rx', 'radiografia', 'rx tórax', 'raio x'],
        descricao='Radiografia de tórax'
    ),
    'hemograma': Exame(
        id='hemograma',
        nome='Hemograma',
        tipo=TipoExame.LABORATORIAL,
        sinonimos=['hemograma', 'hemograma completo', 'hemo', 'exame de sangue',
                  'leucocitose', 'leucócitos', 'desvio esquerda', 'desvio à esquerda'],
        descricao='Hemograma com leucocitose e desvio à esquerda'
    ),
    'pcr': Exame(
        id='pcr',
        nome='PCR',
        tipo=TipoExame.LABORATORIAL,
        sinonimos=['pcr', 'proteína c reativa', 'proteina c reativa',
                  'pcr elevado', 'pcr alto', 'pcr aumentado'],
        descricao='Proteína C Reativa'
    ),
    'procalcitonina': Exame(
        id='procalcitonina',
        nome='Procalcitonina',
        tipo=TipoExame.LABORATORIAL,
        sinonimos=['procalcitonina', 'pct', 'procalcitonina elevada',
                  'procalcitonina alta', 'procalcitonina aumentada'],
        descricao='Procalcitonina sérica'
    ),
    'cultura_escarro': Exame(
        id='cultura_escarro',
        nome='Cultura de escarro',
        tipo=TipoExame.LABORATORIAL,
        sinonimos=['cultura', 'cultura de escarro', 'cultura escarro',
                  'escarro cultura', 'bacterioscopia', 'pneumococo', 'streptococcus',
                  'haemophilus', 'staphylococcus', 'klebsiella'],
        descricao='Cultura de escarro para bactérias'
    )
}

# Exames de Asma
ASMA_EXAMS = {
    'espirometria': Exame(
        id='espirometria',
        nome='Espirometria',
        tipo=TipoExame.CLINICO,
        sinonimos=['espirometria', 'prova de função pulmonar', 'pfp',
                  'teste de sopro', 'exame do pulmão', 'teste pulmonar',
                  'vef1', 'vef 1', 'reversibilidade', 'broncodilatador'],
        descricao='Espirometria com prova broncodilatadora'
    ),
    'broncoprovocacao': Exame(
        id='broncoprovocacao',
        nome='Teste de broncoprovocação',
        tipo=TipoExame.CLINICO,
        sinonimos=['broncoprovocação', 'teste de metacolina',
                  'teste de exercício', 'provocação brônquica',
                  'teste de hiperresponsividade', 'metacolina'],
        descricao='Teste de broncoprovocação'
    ),
    'feno': Exame(
        id='feno',
        nome='FeNO',
        tipo=TipoExame.LABORATORIAL,
        sinonimos=['feno', 'óxido nítrico', 'oxido nitrico exalado',
                  'no exalado', 'feno elevado', 'feno alto'],
        descricao='Óxido nítrico exalado'
    ),
    'resposta_terapeutica': Exame(
        id='resposta_terapeutica',
        nome='Resposta terapêutica',
        tipo=TipoExame.CLINICO,
        sinonimos=['broncodilatador', 'bd', 'bombinha', 'salbutamol',
                  'melhora com bd', 'respondeu ao bd', 'aliviou com bombinha',
                  'corticoide inalatório', 'budesonida', 'fluticasona',
                  'resposta ao tratamento', 'melhorou com remédio'],
        descricao='Resposta a broncodilatador ou corticoide inalatório'
    )
}


# ==================== DOENÇAS ====================

DISEASES = {
    'tuberculose_pulmonar': Doenca(
        id='tuberculose_pulmonar',
        nome='Tuberculose Pulmonar',
        codigo_cid='A15.0',
        descricao='Tuberculose do pulmão confirmada por exame bacteriológico e histológico'
    )
}


# ==================== REGRAS DE DIAGNÓSTICO ====================

TB_RULES = {
    'R1': Regra(
        id='R1',
        nome='Sintomas Clínicos',
        condicoes={
            'tosse_mais_3_semanas': True,
            'febre_diaria': True,
            'perda_peso': True,
            'sudorese_noturna': True
        },
        probabilidade=0.30,
        id_doenca='tuberculose_pulmonar',
        requer_todos=True,
        descricao='Sintomas clínicos clássicos de TB: tosse > 3 semanas, febre, perda de peso e sudorese noturna'
    ),
    
    'R2': Regra(
        id='R2',
        nome='Exames de Imagem Sugestivos',
        condicoes={
            'raio_x_alterado': True,  # condensação ou derrame
            'tc_alterada': True
        },
        probabilidade=0.40,
        id_doenca='tuberculose_pulmonar',
        requer_todos=False,  # Pelo menos um
        descricao='Alterações radiológicas sugestivas de TB em Raio-X ou TC de tórax'
    ),
    
    'R3': Regra(
        id='R3',
        nome='IGRA Positivo',
        condicoes={
            'igra_positivo': True
        },
        probabilidade=0.40,
        id_doenca='tuberculose_pulmonar',
        requer_todos=True,
        descricao='Teste IGRA positivo indicando infecção por TB'
    ),
    
    'R4': Regra(
        id='R4',
        nome='PPD Positivo',
        condicoes={
            'ppd_positivo': True
        },
        probabilidade=0.40,
        id_doenca='tuberculose_pulmonar',
        requer_todos=True,
        descricao='Teste PPD positivo (> 5-10mm dependendo do contexto)'
    ),
    
    'R5': Regra(
        id='R5',
        nome='Exame Confirmatório',
        condicoes={
            'baciloscopia_positiva': True,
            'cultura_positiva': True
        },
        probabilidade=0.80,
        id_doenca='tuberculose_pulmonar',
        requer_todos=False,  # Pelo menos um
        descricao='Confirmação bacteriológica: baciloscopia ou cultura positiva'
    )
}

# Regras de Pneumonia
PNEUMONIA_RULES = {
    'R1': Regra(
        id='R1',
        nome='Sintomas Clínicos',
        condicoes={
            'febre_alta': True,
            'tosse_produtiva': True,
            'dor_toracica': True,
            'dispneia': True,
            'mal_estar': True
        },
        probabilidade=0.30,
        id_doenca='pneumonia',
        requer_todos=True,
        descricao='Sintomas clínicos de pneumonia: febre alta, tosse produtiva, dor torácica, dispneia e mal-estar'
    ),
    'R2': Regra(
        id='R2',
        nome='Exames de Imagem Sugestivos',
        condicoes={
            'raio_x_consolidacao': True,
            'raio_x_infiltrado': True,
            'raio_x_broncograma': True,
            'raio_x_derrame': True
        },
        probabilidade=0.40,
        id_doenca='pneumonia',
        requer_todos=False,
        descricao='Raio-X com consolidação alveolar, infiltrado lobar, broncograma aéreo ou derrame pleural'
    ),
    'R3': Regra(
        id='R3',
        nome='Hemograma Alterado',
        condicoes={
            'leucocitose': True,
            'desvio_esquerda': True
        },
        probabilidade=0.40,
        id_doenca='pneumonia',
        requer_todos=True,
        descricao='Hemograma com leucocitose (>10.000/mm³) e desvio à esquerda'
    ),
    'R4': Regra(
        id='R4',
        nome='Marcadores Inflamatórios Elevados',
        condicoes={
            'pcr_elevado': True,
            'procalcitonina_elevada': True
        },
        probabilidade=0.40,
        id_doenca='pneumonia',
        requer_todos=False,
        descricao='PCR e/ou procalcitonina elevadas'
    ),
    'R5': Regra(
        id='R5',
        nome='Exame Confirmatório',
        condicoes={
            'cultura_positiva': True
        },
        probabilidade=0.80,
        id_doenca='pneumonia',
        requer_todos=False,
        descricao='Cultura de escarro positiva para bactéria'
    )
}

# Regras de Asma
ASMA_RULES = {
    'R1': Regra(
        id='R1',
        nome='Sintomas Clínicos',
        condicoes={
            'dispneia_recorrente': True,
            'chiado': True,
            'tosse_seca': True,
            'desencadeantes': True
        },
        probabilidade=0.30,
        id_doenca='asma',
        requer_todos=True,
        descricao='Sintomas clínicos de asma: dispneia recorrente, chiado, tosse seca e desencadeantes'
    ),
    'R2': Regra(
        id='R2',
        nome='Espirometria com Reversibilidade',
        condicoes={
            'vef1_reduzido': True,
            'reversibilidade_positiva': True
        },
        probabilidade=0.40,
        id_doenca='asma',
        requer_todos=True,
        descricao='VEF1 reduzido com reversibilidade ≥12% após broncodilatador'
    ),
    'R3': Regra(
        id='R3',
        nome='Teste de Broncoprovocação Positivo',
        condicoes={
            'broncoprovocacao_positiva': True
        },
        probabilidade=0.40,
        id_doenca='asma',
        requer_todos=True,
        descricao='Hiperresponsividade brônquica demonstrada'
    ),
    'R4': Regra(
        id='R4',
        nome='FeNO Elevado',
        condicoes={
            'feno_elevado': True
        },
        probabilidade=0.40,
        id_doenca='asma',
        requer_todos=True,
        descricao='FeNO >35 ppb indicando inflamação eosinofílica'
    ),
    'R5': Regra(
        id='R5',
        nome='Resposta Terapêutica',
        condicoes={
            'resposta_bd': True,
            'resposta_corticoide': True
        },
        probabilidade=0.80,
        id_doenca='asma',
        requer_todos=False,
        descricao='Melhora significativa com broncodilatador ou corticoide inalatório'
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
SISTEMA_MULTI_DOENCAS = {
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
        if symptom.corresponde(text):
            return symptom
    return None


def obter_exame_por_texto(text: str) -> Optional[Exame]:
    """Encontra um exame baseado no texto"""
    for exam in TB_EXAMS.values():
        if exam.corresponde(text):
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
    return [exam for exam in TB_EXAMS.values() if exam.type == TipoExame.IMAGEM]


def obter_exames_laboratorio() -> List[Exame]:
    """Retorna apenas exames laboratoriais"""
    return [exam for exam in TB_EXAMS.values() if exam.type == TipoExame.LABORATORIAL]
