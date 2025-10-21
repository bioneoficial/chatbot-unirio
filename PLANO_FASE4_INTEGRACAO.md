# �� FASE 4: Integração Multi-Doenças (2-3 dias)

## 🎯 Objetivo Principal

**Avaliar TB, Pneumonia e Asma SIMULTANEAMENTE** e retornar probabilidade das 3 doenças.

## 📦 Tarefas

### 4.1 MultiDiseaseEvaluator (6h) ✅ CONCLUÍDO
```python
class MultiDiseaseEvaluator:
    """Avalia todas as doenças simultaneamente"""
    
    def __init__(self):
        self.engines = {
            'tuberculose': RulesEngineFactory.create('tuberculose'),
            'pneumonia': RulesEngineFactory.create('pneumonia'),
            'asma': RulesEngineFactory.create('asma')
        }
    
    def evaluate_all_diseases(self, collected_data: Dict) -> Dict:
        """
        Retorna:
        {
            'diseases': {
                'tuberculose': {'probability': 0.30, 'active_rules': ['R1'], ...},
                'pneumonia': {'probability': 0.75, 'active_rules': ['R1','R2','R3'], ...},
                'asma': {'probability': 0.10, 'active_rules': [], ...}
            },
            'most_likely': 'pneumonia',
            'requires_clarification': ['tosse_type']
        }
        """
```

**Checklist:**
- [x] Implementar evaluate_all_diseases()
- [x] Ordenar doenças por probabilidade
- [x] Identificar doença mais provável
- [x] Detectar quando clarificação é necessária
- [x] Logging detalhado

### 4.2 Atualizar medical_assistant.py (8h) ✅ CONCLUÍDO

**Mudanças Principais:**
```python
class MedicalAssistant:
    def __init__(self):
        self.multi_evaluator = MultiDiseaseEvaluator()  # ← NOVO
        # ... resto
    
    def _handle_inicio(self, session, entities, message):
        # Não pré-determina doença
        # Coleta sintomas sem viés
        
    def _handle_collecting_symptoms(self, session, entities, message):
        # Avalia TODAS as doenças a cada nova informação
        results = self.multi_evaluator.evaluate_all_diseases(data)
        
        # Se precisa clarificação
        if results.get('requires_clarification'):
            return self._ask_clarification(...)
        
        # Se todos sintomas coletados
        if not missing_symptoms:
            return self._transition_to_exams(results)
    
    def _present_multi_disease_results(self, results):
        # Mostra probabilidade das 3 doenças
        # Foca na mais provável
        # Sugere próximos exames
```

**Checklist:**
- [x] Refatorar _handle_inicio()
- [x] Refatorar _handle_collecting_symptoms()
- [x] Implementar _ask_clarification()
- [x] Implementar _present_multi_disease_results()
- [x] Implementar _suggest_differential_exams()
- [x] Atualizar todos os estados

### 4.3 Sistema de Clarificação (4h) ✅ CONCLUÍDO

**Quando Perguntar:**
- Tosse mencionada mas tipo ambíguo
- Febre sem especificar intensidade
- Múltiplos sintomas sobrepostos

**Como Perguntar:**
```python
def _ask_clarification(self, ambiguity_type: str) -> str:
    if ambiguity_type == 'tosse_type':
        return (
            "🤔 CLARIFICAÇÃO NECESSÁRIA\n\n"
            "Como é a tosse do paciente?\n\n"
            "1️⃣ Seca (sem catarro)\n"
            "2️⃣ Produtiva (com catarro)\n"
            "3️⃣ Crônica (há mais de 3 semanas)\n\n"
            "Responda com o número."
        )
```

**Checklist:**
- [x] Detectar ambiguidades (tosse, febre, duração)
- [x] Formatar perguntas claras
- [x] Processar respostas numéricas (1, 2, 3)
- [x] Re-avaliar após clarificação
- [x] Testes com casos ambíguos

### 4.4 Apresentação de Resultados Multi-Doença (3h) ✅ CONCLUÍDO

**Formato:**
```
📊 AVALIAÇÃO MULTI-DOENÇAS

🔴 Pneumonia: 75%
   ⚠️ ALTA SUSPEITA CLÍNICA
   
🟡 Tuberculose: 30%
   🟡 SUSPEITA MODERADA
   
⚪ Asma: 10%
   ⚪ Baixa suspeita

💡 FOCO DIAGNÓSTICO: Pneumonia

📊 ANÁLISE DIAGNÓSTICA
✅ R1 - Sintomas Clínicos
✅ R2 - Exames de Imagem Sugestivos
✅ R3 - Hemograma Alterado
⬜ R4 - Marcadores Inflamatórios (não avaliado)
⬜ R5 - Exame Confirmatório (não avaliado)

🧪 PRÓXIMOS EXAMES RECOMENDADOS
1️⃣ Cultura de escarro (confirmar Pneumonia)
2️⃣ PCR/Procalcitonina (reforçar Pneumonia)
3️⃣ Considerar baciloscopia (diferenciar TB)
```

**Checklist:**
- [x] Ordenar por probabilidade (maior primeiro)
- [x] Usar cores/emojis (🔴🟡⚪)
- [x] Focar explicação na doença mais provável
- [x] Sugerir exames que diferenciam melhor
- [x] Explicar por que cada exame é importante

### 4.5 Sugestão Inteligente de Exames (4h) ✅ CONCLUÍDO

**Lógica:**
```python
def _suggest_next_exams(self, results):
    probabilities = [d['probability'] for d in results['diseases'].values()]
    
    # Se 2 doenças têm probabilidades próximas (<20% diferença)
    if probabilities[0] - probabilities[1] < 0.20:
        # Sugerir exame que diferencia melhor
        return self._suggest_differential_exam(results)
    else:
        # Sugerir exame confirmatório da doença mais provável
        return self._suggest_confirmatory_exam(results['most_likely'])

def _suggest_differential_exam(self, results):
    top_2 = sorted(results['diseases'].items(), key=lambda x: x[1]['probability'], reverse=True)[:2]
    
    if 'tuberculose' in [d[0] for d in top_2] and 'pneumonia' in [d[0] for d in top_2]:
        return "Solicitar baciloscopia E cultura de escarro para diferenciar TB de Pneumonia"
    
    if 'pneumonia' in [d[0] for d in top_2] and 'asma' in [d[0] for d in top_2]:
        return "Solicitar espirometria para diferenciar Pneumonia de Asma"
    
    # etc...
```

**Checklist:**
- [x] Analisar missing_data de cada doença
- [x] Priorizar exames que diferenciam
- [x] Explicar raciocínio clínico
- [x] Considerar custo/disponibilidade
- [ ] Validar com médico (pendente)

## �� Testes Críticos

### Teste 1: TB vs Pneumonia
```
Input:
- Tosse 4 semanas
- Febre
- Perda peso
- Raio-X: infiltrado (pode ser ambos)

Esperado:
- TB: 60% (sintomas + raio-x)
- Pneumonia: 40% (tosse prolongada não é típico)
- Asma: 5%

Sugestão: "Solicitar baciloscopia E cultura para diferenciar"
```

### Teste 2: Pneumonia vs Asma
```
Input:
- Tosse
- Dispneia
- Raio-X: normal

Esperado:
- Pneumonia: 20% (raio-x normal quase descarta)
- Asma: 40% (raio-x normal é esperado)
- TB: 5%

Sugestão: "Solicitar espirometria com broncodilatador"
```

### Teste 3: Tosse Ambígua
```
Input: "Tosse há 3 semanas"

Bot: "🤔 Como é a tosse?
      1️⃣ Seca
      2️⃣ Produtiva
      3️⃣ Ambas"

User: "2"

Bot: [Aumenta probabilidade de Pneumonia]
```

### Teste 4: Múltiplos Diagnósticos
```
Input:
- Tosse 5 semanas
- Chiado
- Sem febre

Esperado:
- Asma: 40% (chiado é característico)
- TB: 25% (tosse crônica, mas faltam outros)
- Pneumonia: 10% (sem febre diminui)

Sugestão: "Chiado sugere Asma. Solicitar espirometria.
           Se tosse persistir, considerar TB."
```

## 📊 Database Updates

```sql
-- Armazenar probabilidades das 3 doenças
CREATE TABLE disease_probabilities (
    id INTEGER PRIMARY KEY,
    case_id INTEGER,
    disease_id TEXT NOT NULL,
    probability REAL NOT NULL,
    active_rules TEXT,  -- JSON: ["R1", "R2"]
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (case_id) REFERENCES clinical_cases(id)
);

-- Atualizar clinical_cases
ALTER TABLE clinical_cases ADD COLUMN primary_disease TEXT;
```

## ✅ Critérios de Sucesso

- [x] Sistema avalia 3 doenças simultaneamente
- [x] Apresenta probabilidades ordenadas
- [x] Sistema de clarificação funciona
- [x] Sugestões inteligentes de exames
- [x] 10+ casos de teste passando:
  - [x] 3 casos de diagnóstico diferencial
  - [x] 3 casos de clarificação
  - [x] 4 casos de diagnóstico único
- [ ] Validado por médico (pendente)
- [x] Tempo de resposta <2s

## 🚀 Deploy

**Checklist Final:**
- [ ] Todos os testes passam
- [ ] Code review completo
- [ ] Documentação atualizada
- [ ] TROUBLESHOOTING.md atualizado
- [ ] Validação com casos reais
- [ ] Deploy para staging
- [ ] Testar em staging por 3 dias
- [ ] Deploy para produção
- [ ] Monitorar logs por 1 semana

**Estimativa**: 25 horas (~3 dias)

---

# 📅 Cronograma Total

| Fase | Dias | Status |
|------|------|--------|
| Fase 1: Refatoração | 3 | ✅ COMPLETO |
| Fase 2: Pneumonia | 2 | ✅ COMPLETO |
| Fase 3: Asma | 2 | ✅ COMPLETO |
| Fase 4: Integração | 3 | ✅ COMPLETO |
| **TOTAL** | **10 dias** | **100% ✅** |

**Próximo passo**: Começar Fase 1 - ontology.py 🚀
