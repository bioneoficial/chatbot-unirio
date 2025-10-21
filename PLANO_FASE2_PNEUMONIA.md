# 🫁 FASE 2: Implementação Pneumonia (2 dias)

## 🎯 Objetivos

1. Implementar PneumoniaRulesEngine
2. Implementar PneumoniaRecommendationEngine
3. Formatação WhatsApp específica
4. Testes completos

## �� Tarefas

### 2.1 PneumoniaRulesEngine (6h) ✅ CONCLUÍDO
```python
class PneumoniaRulesEngine(BaseRulesEngine):
    def _evaluate_rule_1(self, data):
        # R1: Febre alta + tosse produtiva + dor + dispneia + mal-estar (30%)
        
    def _evaluate_rule_2(self, data):
        # R2: Raio-X com consolidação/infiltrado/broncograma (40%)
        
    def _evaluate_rule_3(self, data):
        # R3: Hemograma com leucocitose + desvio esquerda (40%)
        
    def _evaluate_rule_4(self, data):
        # R4: PCR/Procalcitonina elevadas (40%)
        
    def _evaluate_rule_5(self, data):
        # R5: Cultura positiva para bactéria (80%)
```

**Checklist:**
- [x] Implementar os 5 métodos _evaluate_rule_X
- [x] Adicionar detecção de achados radiológicos
- [x] Implementar parsing de valores laboratoriais
- [x] Testar com 5 casos de pneumonia
- [x] Code review

### 2.2 PneumoniaRecommendationEngine (4h) ✅ CONCLUÍDO
```python
class PneumoniaRecommendationEngine(BaseRecommendationEngine):
    def recommend_exams(self, active_rules, collected_data):
        # Sugerir hemograma, raio-x, cultura, etc
        
    def recommend_conduct(self, probability, active_rules):
        if probability >= 0.95:
            # Antibioticoterapia empírica imediata
        elif probability >= 0.70:
            # Solicitar cultura + iniciar ATB
        else:
            # Complementar investigação
```

**Checklist:**
- [x] Sugestões de exames por probabilidade
- [x] Esquemas de antibiótico-terapia
- [x] Critérios de internação (CURB-65)
- [x] Testes unitários

### 2.3 Formatação WhatsApp (2h) ✅ CONCLUÍDO
- [x] Emoji 🫁 para pneumonia
- [x] Texto explicativo de regras
- [x] Formatação de resultado
- [x] Mensagens de recomendação

### 2.4 Testes (4h) ✅ CONCLUÍDO

**Casos de Teste:**

1. **Pneumonia Confirmada (95%)**
```
Sintomas: Febre 39°C, tosse produtiva catarro verde, dor torácica
Exames: RX com consolidação lobo inferior D, leucócitos 18.000, cultura S. pneumoniae
Esperado: R1+R2+R3+R5 = 95%
```

2. **Pneumonia Provável (70%)**
```
Sintomas: Febre 38.5°C, tosse produtiva, dispneia
Exames: RX com infiltrado, leucócitos 14.000
Esperado: R1+R2+R3 = 70%
```

3. **Pneumonia Suspeita (30%)**
```
Sintomas: Febre 38°C, tosse produtiva, mal-estar
Exames: Nenhum
Esperado: R1 = 30%
```

## 📊 Registro no Factory

```python
# rules_engine.py
class RulesEngineFactory:
    _engines = {
        'tuberculose': TBRulesEngine,
        'pneumonia': PneumoniaRulesEngine,  # ← ADICIONAR
        'asma': None
    }
```

## ✅ Critérios de Sucesso

- [x] PneumoniaRulesEngine funcionando
- [x] 3 casos de teste passando
- [x] Recomendações médicas corretas
- [x] Integrado ao Factory
- [x] TB continua funcionando

**Estimativa**: 16 horas (~2 dias)
