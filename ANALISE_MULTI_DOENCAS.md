# 📊 Análise para Implementação Multi-Doenças

## 🎯 Objetivo
Expandir o chatbot diagnóstico para suportar **3 doenças pulmonares**:
- ✅ **Tuberculose** (já implementada)
- 🆕 **Pneumonia** (a implementar)
- 🆕 **Asma** (a implementar)

---

## ✅ Estado Atual do Sistema (Tuberculose)

### **Arquitetura Implementada**
```
WhatsApp → Twilio → Flask (app.py)
                      ↓
              medical_assistant.py (Orquestrador)
                      ↓
         ┌────────────┼────────────┐
         ↓            ↓            ↓
    session_mgr  entity_ext  rules_engine
         ↓            ↓            ↓
         database.py ← ontology.py
```

### **Módulos Funcionais**
✅ `ontology.py` - Define TB symptoms, exams, rules  
✅ `database.py` - SQLite com sessions, cases, symptoms, exams  
✅ `session_manager.py` - Gerencia estados e dados coletados  
✅ `entity_extractor.py` - Extrai sintomas/exames via regex + sinônimos  
✅ `rules_engine.py` - Avalia 5 regras de TB + combinações especiais  
✅ `recommendation_engine.py` - Sugere exames e condutas  
✅ `whatsapp_interface.py` - Formata mensagens para WhatsApp  
✅ `medical_assistant.py` - Orquestra fluxo conversacional  

### **Fluxo Conversacional TB**
1. Estado `INICIO` → coleta sintomas
2. Estado `COLETANDO_SINTOMAS` → valida 4 sintomas obrigatórios
3. Estado `COLETANDO_EXAMES_IMAGEM` → raio-x/TC
4. Estado `COLETANDO_EXAMES_LAB` → baciloscopia, cultura, IGRA, PPD
5. Estado `APRESENTANDO_RESULTADO` → probabilidade + recomendações
6. Comando `SALVAR` → persiste caso no DB

### **Regras TB Implementadas**
| Regra | Condições | Prob. | Status |
|-------|-----------|-------|--------|
| R1 | 4 sintomas (tosse, febre, perda peso, suor) | 30% | ✅ |
| R2 | Raio-X/TC alterado | 40% | ✅ |
| R3 | IGRA positivo | 40% | ✅ |
| R4 | PPD positivo | 40% | ✅ |
| R5 | Baciloscopia/Cultura positiva | 80% | ✅ |

**Combinações Especiais:**
- R1+R2 = 70%
- R1+R3 = 70%
- R1+R4 = 70%
- R1+R5 = 95%

---

## 🆕 Regras Propostas: Pneumonia

### **Sintomas (R1 - 30%)**
- ✅ Febre alta (≥38°C)
- ✅ Tosse produtiva (com catarro)
- ✅ Dor torácica
- ✅ Falta de ar (dispneia)
- ✅ Mal-estar geral

**Todos obrigatórios para ativar R1**

### **Exames de Imagem (R2 - 40%)**
- ✅ Raio-X: consolidações alveolares, infiltrado lobar, broncograma aéreo
- ✅ TC: derrame pleural associado

**Pelo menos um alterado**

### **Hemograma (R3 - 40%)**
- ✅ Leucocitose (>10.000/mm³)
- ✅ Desvio à esquerda (neutrofilia com bastonetes)

### **Marcadores Inflamatórios (R4 - 40%)**
- ✅ PCR elevado
- ✅ Procalcitonina elevada

**Pelo menos um alterado**

### **Confirmatório (R5 - 80%)**
- ✅ Cultura de escarro positiva (S. pneumoniae, H. influenzae)
- ✅ PCR molecular positivo

**Pelo menos um positivo**

### **Combinações Especiais**
- R1 + R2 = 70%
- R1 + R3 = 70%
- R1 + R4 = 70%
- R1 + R5 = 95%

---

## 🆕 Regras Propostas: Asma

### **Sintomas (R1 - 30%)**
- ✅ Episódios recorrentes de dispneia
- ✅ Chiado no peito (sibilos)
- ✅ Tosse seca (noite/manhã)
- ✅ Desencadeada por: esforço, poeira, fumaça, alérgenos

**Todos obrigatórios para ativar R1**

### **Espirometria (R2 - 40%)**
- ✅ VEF1 reduzido
- ✅ Reversibilidade ≥12% após broncodilatador

**Ambos necessários**

### **Broncoprovocação (R3 - 40%)**
- ✅ Teste de metacolina positivo
- ✅ Teste de exercício positivo
- ✅ Hiperresponsividade brônquica

**Pelo menos um positivo**

### **FeNO (R4 - 40%)**
- ✅ Óxido nítrico exalado >35 ppb
- ✅ Sugere inflamação eosinofílica

### **Resposta Terapêutica (R5 - 80%)**
- ✅ Melhora significativa com broncodilatador
- ✅ Melhora com corticosteroide inalatório

**Pelo menos um com resposta positiva**

### **Combinações Especiais**
- R1 + R2 = 70%
- R1 + R3 = 70%
- R1 + R4 = 70%
- R1 + R5 = 95%

---

## 🔍 Análise Comparativa das 3 Doenças

### **Similaridades Estruturais**
✅ Todas têm 5 regras  
✅ Mesma estrutura de probabilidades (30%, 40%, 40%, 40%, 80%)  
✅ Mesmas combinações especiais (70% e 95%)  
✅ R1 sempre = sintomas clínicos (30%)  
✅ R5 sempre = confirmatório (80%)  

### **Sintomas Sobrepostos (⚠️ ATENÇÃO)**

| Sintoma | TB | Pneumonia | Asma |
|---------|-----|-----------|------|
| **Tosse** | ✅ Crônica (>3 sem) | ✅ Produtiva | ✅ Seca |
| **Febre** | ✅ Diária | ✅ Alta (≥38°C) | ❌ |
| **Dispneia** | ❌ | ✅ | ✅ Recorrente |
| **Dor torácica** | ❌ | ✅ | ❌ |
| **Perda peso** | ✅ | ❌ | ❌ |
| **Sudorese noturna** | ✅ | ❌ | ❌ |
| **Chiado (sibilos)** | ❌ | ❌ | ✅ |
| **Mal-estar** | ❌ | ✅ | ❌ |

**🚨 PROBLEMA CRÍTICO:** Tosse está presente nas 3 doenças com características diferentes!

### **Exames Sobrepostos**

| Exame | TB | Pneumonia | Asma |
|-------|-----|-----------|------|
| **Raio-X tórax** | ✅ | ✅ | ❌ |
| **TC tórax** | ✅ | ✅ | ❌ |
| **Cultura escarro** | ✅ BK | ✅ Bactérias | ❌ |
| **Espirometria** | ❌ | ❌ | ✅ |
| **Hemograma** | ❌ | ✅ | ❌ |
| **PCR/Procalcitonina** | ❌ | ✅ | ❌ |
| **FeNO** | ❌ | ❌ | ✅ |
| **IGRA/PPD** | ✅ | ❌ | ❌ |

---

## ❓ Perguntas e Considerações Críticas

### **1. Seleção de Doença**

**Pergunta**: Como o sistema decidirá qual doença investigar?

**Opções**:
- 🅰️ **Médico escolhe** no início ("NOVO TB", "NOVO PNEUMONIA", "NOVO ASMA")
- 🅱️ **Sintomas direcionam** (bot pergunta sintomas iniciais e sugere doença)
- 🅒️ **Avalia todas simultaneamente** (retorna 3 probabilidades diferentes)

**Recomendação**: Opção 🅰️ por simplicidade inicial

### **2. Diferenciação de Tosse**

**Pergunta**: Como diferenciar tosse crônica (TB) vs produtiva (Pneumonia) vs seca (Asma)?

**Opções**:
- 🅰️ Bot pergunta: "Qual tipo de tosse? (1) Crônica >3 sem (2) Produtiva com catarro (3) Seca"
- 🅱️ Entity extractor detecta automaticamente ("tosse produtiva", "tosse seca")
- 🅒️ Considera qualquer tosse para todas as doenças

**Recomendação**: Opção 🅱️ com fallback para 🅰️

### **3. Banco de Dados**

**Pergunta**: Estrutura atual suporta múltiplas doenças?

**Análise**:
```sql
-- Tabela atual
CREATE TABLE clinical_cases (
    id INTEGER PRIMARY KEY,
    session_id INTEGER,
    disease_id TEXT,  -- ← EXISTE! Pode armazenar 'tuberculose', 'pneumonia', 'asma'
    probability REAL,
    ...
)
```

**Status**: ✅ **Já suporta!** Campo `disease_id` já existe.

### **4. Rules Engine**

**Pergunta**: Modificar arquivo único ou criar arquivos separados?

**Opções**:
- 🅰️ `rules_engine_tb.py`, `rules_engine_pneumonia.py`, `rules_engine_asma.py`
- 🅱️ `rules_engine.py` com factory pattern: `RulesEngine.create('tuberculose')`
- 🅒️ `rules_engine.py` único com todas as regras + parâmetro `disease`

**Recomendação**: Opção 🅱️ (escalável e organizado)

### **5. Ontologia**

**Pergunta**: Como organizar sintomas/exames de múltiplas doenças?

**Proposta**:
```python
# ontology.py
TB_SYMPTOMS = {...}
PNEUMONIA_SYMPTOMS = {...}
ASMA_SYMPTOMS = {...}

TB_EXAMS = {...}
PNEUMONIA_EXAMS = {...}
ASMA_EXAMS = {...}

TB_RULES = {...}
PNEUMONIA_RULES = {...}
ASMA_RULES = {...}

TB_COMBINATIONS = {...}
PNEUMONIA_COMBINATIONS = {...}
ASMA_COMBINATIONS = {...}

# Dicionário mestre
DISEASES = {
    'tuberculose': {
        'symptoms': TB_SYMPTOMS,
        'exams': TB_EXAMS,
        'rules': TB_RULES,
        'combinations': TB_COMBINATIONS
    },
    'pneumonia': {...},
    'asma': {...}
}
```

### **6. Fluxo Conversacional**

**Pergunta**: Estados precisam mudar?

**Análise**:
- `INICIO` → OK (adicionar seleção de doença)
- `COLETANDO_SINTOMAS` → OK (depende da doença selecionada)
- `COLETANDO_EXAMES_IMAGEM` → OK (TB e Pneumonia usam, Asma não)
- `COLETANDO_EXAMES_LAB` → OK (cada doença tem seus exames)
- `APRESENTANDO_RESULTADO` → OK (universal)

**Status**: ✅ Fluxo atual é reutilizável com pequenas adaptações

### **7. Entity Extractor**

**Pergunta**: Como detectar sintomas/exames específicos de cada doença?

**Proposta**:
```python
# entity_extractor.py

def extract_all(self, message: str, disease: str = 'tuberculose'):
    """Extrai entidades baseado na doença sendo investigada"""
    
    symptoms_dict = DISEASES[disease]['symptoms']
    exams_dict = DISEASES[disease]['exams']
    
    # Usa dicionários específicos da doença
    symptoms = self.extract_symptoms(message, symptoms_dict)
    exams = self.extract_exams(message, exams_dict)
    ...
```

### **8. Recomendações**

**Pergunta**: Sistema de recomendações precisa ser disease-specific?

**Análise**:
- TB: Solicita baciloscopia, cultura, IGRA/PPD
- Pneumonia: Solicita hemograma, PCR, cultura
- Asma: Solicita espirometria, FeNO, broncoprovocação

**Status**: ⚠️ Sim, precisa ser adaptado por doença

---

## 🏗️ Arquitetura Multi-Doenças Proposta

```
┌─────────────────────────────────────────┐
│          medical_assistant.py           │
│  • Recebe: doença selecionada           │
│  • Inicializa modules com disease_id    │
└──────────────┬──────────────────────────┘
               │
      ┌────────┴────────┐
      ↓                 ↓
┌──────────────┐  ┌──────────────────┐
│ session_mgr  │  │ entity_extractor │
│ + disease_id │  │ + disease_id     │
└──────┬───────┘  └────────┬─────────┘
       │                   │
       ↓                   ↓
┌─────────────────────────────────┐
│        rules_engine.py          │
│ factory = RulesEngine.create()  │
│  ├─ TBRulesEngine              │
│  ├─ PneumoniaRulesEngine       │
│  └─ AsmaRulesEngine            │
└────────────┬────────────────────┘
             ↓
┌──────────────────────────────────┐
│         ontology.py              │
│  DISEASES = {                    │
│    'tuberculose': {...},         │
│    'pneumonia': {...},           │
│    'asma': {...}                 │
│  }                               │
└──────────────────────────────────┘
```

---

## 📋 Gaps Identificados

### **Código Atual**
❌ Não suporta seleção de doença no início  
❌ Entity extractor hardcoded para TB  
❌ Rules engine hardcoded para TB  
❌ Recommendation engine hardcoded para TB  
❌ WhatsApp formatter não diferencia doenças  

### **Dados Necessários Faltando**
❌ Sinônimos completos para sintomas de Pneumonia  
❌ Sinônimos completos para sintomas de Asma  
❌ Padrões regex para novos exames (hemograma, PCR, espirometria, FeNO)  
❌ Valores de referência para exames laboratoriais  

---

## 🎯 Decisões de Design Recomendadas

1. **✅ Seleção de Doença**: Médico escolhe no início
   - Comando: `NOVO TB`, `NOVO PNEUMONIA`, `NOVO ASMA`
   - Armazena em `session.disease_id`

2. **✅ Diferenciação de Sintomas**: Entity extractor baseado em sinônimos específicos
   - "tosse produtiva", "tosse com catarro" → Pneumonia
   - "tosse seca", "tosse noturna" → Asma
   - "tosse crônica", "tosse há 4 semanas" → TB

3. **✅ Organização de Código**: Factory Pattern
   - `RulesEngine.create(disease='tuberculose')` → `TBRulesEngine`
   - `RecommendationEngine.create(disease='pneumonia')` → `PneumoniaRecommendationEngine`

4. **✅ Ontologia**: Dicionário hierárquico por doença
   - `DISEASES['tuberculose']['symptoms']`
   - `DISEASES['pneumonia']['rules']`

5. **✅ Estados**: Reutilizar estados atuais
   - Adicionar lógica condicional baseada em `disease_id`
   - Asma pula estado `COLETANDO_EXAMES_IMAGEM`

---

## 📝 Próximos Passos

### **Antes de Implementar**

1. ✅ **Confirmar decisões de design** com o time
2. ✅ **Validar regras médicas** com especialistas
3. ✅ **Definir sinônimos completos** para Pneumonia e Asma
4. ✅ **Criar matriz de diagnóstico diferencial** (sugestão do colega)

### **Implementação Faseada**

**FASE 1**: Refatoração Multi-Doença (3-4 dias)
- Criar estrutura `DISEASES` em `ontology.py`
- Implementar factory pattern em `rules_engine.py`
- Adicionar parâmetro `disease_id` em todos os módulos
- Atualizar `medical_assistant.py` para suportar seleção

**FASE 2**: Pneumonia (2-3 dias)
- Adicionar sintomas/exames em `ontology.py`
- Implementar `PneumoniaRulesEngine`
- Criar `PneumoniaRecommendationEngine`
- Testes completos

**FASE 3**: Asma (2-3 dias)
- Adicionar sintomas/exames em `ontology.py`
- Implementar `AsmaRulesEngine`
- Criar `AsmaRecommendationEngine`
- Testes completos

**FASE 4**: Validação (1-2 dias)
- Testes cruzados das 3 doenças
- Validação com casos reais
- Ajustes finais

**Total Estimado**: 8-12 dias

---

## ❓ Perguntas para Você

1. **Seleção de Doença**: Prefere comando explícito (`NOVO TB`) ou bot pergunta?
2. **Prioridade**: Implementar Pneumonia e Asma juntas ou uma de cada vez?
3. **Validação Médica**: Tem acesso a especialistas para validar regras?
4. **Matriz Diferencial**: Quer que eu crie a matriz comparativa agora?
5. **Sinônimos**: Precisa de ajuda para mapear todos os sinônimos dos sintomas?
6. **Testes**: Tem casos clínicos reais para testar depois?

---

**Aguardo suas respostas para criar o PLANO_IMPLEMENTACAO_MULTI_DOENCAS.md detalhado!** 🚀
