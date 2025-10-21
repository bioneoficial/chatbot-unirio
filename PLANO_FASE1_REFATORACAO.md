# 🏗️ FASE 1: Refatoração da Base (3-4 dias)

## 🎯 Objetivos

1. Expandir ontology.py com Pneumonia e Asma
2. Criar Factory Pattern para Rules Engine  
3. Refatorar Entity Extractor para multi-doenças
4. Atualizar Database para múltiplas probabilidades
5. **ZERO regressões em TB**

## 📦 Tarefas Principais

### 1.1 Expandir ontology.py (6h) ✅ CONCLUÍDO
- [x] Criar estrutura hierárquica DISEASES
- [x] Adicionar PNEUMONIA_SYMPTOMS (5 sintomas + sinônimos)
- [x] Adicionar PNEUMONIA_EXAMS (5 exames)
- [x] Adicionar PNEUMONIA_RULES (5 regras + combinações)
- [x] Adicionar ASMA_SYMPTOMS (4 sintomas + sinônimos)
- [x] Adicionar ASMA_EXAMS (4 exames)
- [x] Adicionar ASMA_RULES (5 regras + combinações)

### 1.2 Factory Pattern - rules_engine.py (8h) ✅ CONCLUÍDO
- [x] Criar BaseRulesEngine (classe abstrata)
- [x] Migrar TB para TBRulesEngine
- [x] Implementar RulesEngineFactory
- [x] Criar MultiDiseaseEvaluator (avalia 3 simultaneamente)
- [x] Testar que TB continua funcionando igual

### 1.3 Entity Extractor Multi-Doença (6h) ✅ CONCLUÍDO
- [x] Adicionar extract_for_all_diseases()
- [x] Implementar detecção híbrida de tosse
- [x] Adicionar sinônimos de Pneumonia/Asma
- [x] Implementar detecção de negações
- [x] Sistema de clarificação

### 1.4 Database (2h) ✅ CONCLUÍDO
- [x] Criar tabela disease_probabilities
- [x] Adicionar coluna primary_disease
- [x] Migration script
- [x] Testar backward compatibility

## 📋 Estrutura DISEASES

```python
DISEASES = {
    'tuberculose': {
        'name': 'Tuberculose Pulmonar',
        'emoji': '🦠',
        'symptoms': TB_SYMPTOMS,
        'exams': TB_EXAMS,
        'rules': TB_RULES,
        'combinations': TB_COMBINATIONS
    },
    'pneumonia': {...},
    'asma': {...}
}
```

## ✅ Critérios de Sucesso

- [x] ontology.py tem 3 doenças completas
- [x] Factory Pattern implementado
- [x] TB continua funcionando EXATAMENTE igual
- [x] Testes unitários passam
- [x] Code review aprovado

**Estimativa**: 22 horas (~3 dias)
