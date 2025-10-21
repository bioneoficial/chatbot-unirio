# 🔬 Matriz Diagnóstica Diferencial: TB vs Pneumonia vs Asma

## 📊 Tabela Comparativa Completa

| Característica | Tuberculose | Pneumonia | Asma |
|----------------|-------------|-----------|------|
| **TIPO DE TOSSE** | Crônica (>3 semanas), persistente | Produtiva (com catarro purulento) | Seca, noturna/matinal |
| **FEBRE** | Diária, vespertina, baixa | Alta (≥38°C), aguda | Ausente |
| **DISPNEIA** | Rara, só em casos avançados | Presente, aguda | Recorrente, episódica |
| **DOR TORÁCICA** | Rara | Pleurítica, aguda | Ausente |
| **PERDA DE PESO** | Significativa, progressiva | Ausente | Ausente |
| **SUDORESE** | Noturna, profusa | Ausente | Ausente |
| **CHIADO** | Ausente | Raro | Característico (sibilos) |
| **MAL-ESTAR** | Crônico, moderado | Agudo, intenso | Ausente |
| **EVOLUÇÃO** | Lenta (semanas/meses) | Rápida (dias) | Crônica, episódica |
| **DESENCADEANTES** | Nenhum específico | Infecção respiratória prévia | Alérgenos, exercício, frio |

---

## 🎯 Sintomas Distintivos (Patognomônicos)

### **Tuberculose**
✅ **Suor noturno profuso** (quase exclusivo de TB)  
✅ **Perda de peso >5kg sem explicação**  
✅ **Tosse >3 semanas sem melhora**  
✅ **História de contato com TB**  

### **Pneumonia**
✅ **Febre alta súbita (≥38°C)**  
✅ **Tosse produtiva com escarro purulento**  
✅ **Dor torácica pleurítica ao respirar**  
✅ **Início agudo dos sintomas (<7 dias)**  

### **Asma**
✅ **Chiado no peito (sibilância audível)**  
✅ **Tosse seca noturna que acorda**  
✅ **Sintomas desencadeados por alérgenos**  
✅ **Melhora com broncodilatador**  

---

## 🔍 Perguntas Diferenciais Críticas

### **Para Distinguir TB de Pneumonia**
1. ❓ "Há quanto tempo tem os sintomas?"
   - **TB**: >3 semanas
   - **Pneumonia**: <7 dias

2. ❓ "A tosse tem catarro? De que cor?"
   - **TB**: Pode ter, às vezes com sangue (hemoptise)
   - **Pneumonia**: Sim, purulento (amarelo/verde)

3. ❓ "Tem suor noturno que encharca o travesseiro?"
   - **TB**: **SIM** ← Quase diagnóstico
   - **Pneumonia**: Não

### **Para Distinguir TB de Asma**
1. ❓ "Tem chiado no peito?"
   - **TB**: Não
   - **Asma**: **SIM** ← Característico

2. ❓ "Está perdendo peso?"
   - **TB**: **SIM** ← Importante
   - **Asma**: Não

3. ❓ "Os sintomas pioram à noite?"
   - **TB**: Febre vespertina
   - **Asma**: Tosse e chiado noturnos

### **Para Distinguir Pneumonia de Asma**
1. ❓ "Tem febre?"
   - **Pneumonia**: **SIM** ← Alta
   - **Asma**: Não

2. ❓ "A tosse tem catarro?"
   - **Pneumonia**: **SIM** ← Purulento
   - **Asma**: Não, é seca

3. ❓ "Os sintomas melhoram com bombinha?"
   - **Pneumonia**: Não
   - **Asma**: **SIM** ← Rápido

---

## 📈 Fluxograma de Decisão Inicial

```mermaid
graph TD
    A[Paciente com Tosse] --> B{Quanto tempo?}
    
    B -->|> 3 semanas| C{Tem suor noturno?}
    B -->|< 7 dias| D{Tem febre alta?}
    
    C -->|Sim| TB1[🔴 Suspeita FORTE de TB]
    C -->|Não| C2{Tem perda de peso?}
    
    C2 -->|Sim| TB2[🟡 Suspeita MODERADA de TB]
    C2 -->|Não| E{Tem chiado?}
    
    D -->|Sim| PNM1[🔴 Suspeita FORTE de Pneumonia]
    D -->|Não| E
    
    E -->|Sim| ASM1[🔴 Suspeita FORTE de Asma]
    E -->|Não| F[Investigação aberta]
    
    TB1 --> G[Coletar dados para TB]
    TB2 --> G
    PNM1 --> H[Coletar dados para Pneumonia]
    ASM1 --> I[Coletar dados para Asma]
```

---

## 🧪 Exames Distintivos

### **Raio-X de Tórax**
| Achado | TB | Pneumonia | Asma |
|--------|-----|-----------|------|
| Consolidação | Ápices, segmentos posteriores | Lobos inferiores | Normal |
| Cavitação | Frequente | Rara (abscesso) | Ausente |
| Derrame | Raro | Comum | Ausente |
| Padrão | Infiltrado nodular | Consolidação lobar | Normal |
| Broncograma aéreo | Raro | Comum | Ausente |

### **Laboratório**
| Exame | TB | Pneumonia | Asma |
|-------|-----|-----------|------|
| Leucócitos | Normal ou ↓ | ↑↑ (>15.000) | Normal ou ↑ eos |
| Neutrófilos | Normal | ↑↑ (desvio esq.) | Normal |
| Eosinófilos | Normal | Normal | ↑ |
| PCR | ↑ | ↑↑↑ | Normal/↑ leve |
| Procalcitonina | Normal | ↑↑ | Normal |
| VHS | ↑↑ | ↑ | Normal |

### **Confirmatórios Específicos**
- **TB**: Baciloscopia, Cultura BK, IGRA, PPD
- **Pneumonia**: Cultura de escarro (bactérias), PCR
- **Asma**: Espirometria com BD, FeNO, broncoprovocação

---

## 🎓 Score de Probabilidade Pré-Teste

### **Algoritmo Simplificado**

```python
def calcular_probabilidade_pre_teste(sintomas):
    """
    Calcula probabilidade inicial de cada doença
    baseado apenas em sintomas clínicos
    """
    scores = {
        'tuberculose': 0,
        'pneumonia': 0,
        'asma': 0
    }
    
    # Tuberculose
    if sintomas['tosse_cronica']:  # >3 sem
        scores['tuberculose'] += 30
    if sintomas['suor_noturno']:
        scores['tuberculose'] += 40  # Muito específico!
    if sintomas['perda_peso']:
        scores['tuberculose'] += 20
    if sintomas['febre_vespertina']:
        scores['tuberculose'] += 10
    
    # Pneumonia
    if sintomas['febre_alta']:  # ≥38°C
        scores['pneumonia'] += 30
    if sintomas['tosse_produtiva']:
        scores['pneumonia'] += 30
    if sintomas['dor_toracica']:
        scores['pneumonia'] += 25
    if sintomas['inicio_agudo']:  # <7 dias
        scores['pneumonia'] += 15
    
    # Asma
    if sintomas['chiado']:
        scores['asma'] += 50  # Muito característico!
    if sintomas['tosse_seca_noturna']:
        scores['asma'] += 25
    if sintomas['desencadeantes_alergicos']:
        scores['asma'] += 15
    if sintomas['reversivel_bd']:  # Melhora com bombinha
        scores['asma'] += 10
    
    return scores
```

---

## 🚨 Sinais de Alerta para Diagnóstico Diferencial

### **TB Provável se:**
- ✅ Tosse >3 semanas + suor noturno + perda peso
- ✅ História de contato com TB
- ✅ HIV positivo + sintomas respiratórios
- ✅ Raio-X com cavitação em ápices

### **Pneumonia Provável se:**
- ✅ Febre alta + tosse produtiva + dor torácica
- ✅ Início súbito (<3 dias)
- ✅ Leucocitose >15.000
- ✅ Raio-X com consolidação lobar

### **Asma Provável se:**
- ✅ Sibilância + tosse seca noturna
- ✅ Sintomas episódicos/recorrentes
- ✅ Desencadeado por alérgenos
- ✅ Melhora rápida com broncodilatador

---

## 💡 Recomendações para Implementação no Chatbot

### **1. Perguntas Iniciais Estratégicas**
```
Bot: Para ajudar no diagnóstico, responda:

1️⃣ Há quanto tempo tem os sintomas?
   a) Menos de 1 semana
   b) 1 a 3 semanas  
   c) Mais de 3 semanas

2️⃣ Como é a tosse?
   a) Seca
   b) Com catarro claro
   c) Com catarro amarelo/verde

3️⃣ Tem algum destes sintomas?
   [ ] Chiado no peito
   [ ] Suor noturno intenso
   [ ] Febre alta (≥38°C)
   [ ] Perda de peso
```

### **2. Sistema de Sugestão Inteligente**
Baseado nas respostas iniciais, o bot pode sugerir:

```
"Pelos sintomas iniciais, há maior suspeita de [DOENÇA].
Deseja investigar essa doença ou prefere avaliar outra?"
```

### **3. Modo Multi-Doença**
Para casos ambíguos:

```
"Os sintomas podem indicar mais de uma doença.
Vou coletar dados e calcular probabilidade para:
• Tuberculose
• Pneumonia
• Asma

Ao final, apresento as 3 probabilidades."
```

---

## 📋 Checklist de Implementação

### **Para o Entity Extractor**
- [ ] Detectar "tosse há X semanas/meses" (duração)
- [ ] Diferenciar "tosse seca" vs "tosse produtiva" vs "tosse crônica"
- [ ] Detectar "febre alta" vs "febre vespertina" vs "sem febre"
- [ ] Identificar sinônimos de "chiado" (sibilância, piado, etc)
- [ ] Capturar desencadeantes (poeira, fumaça, exercício)

### **Para o Rules Engine**
- [ ] Implementar lógica de pré-teste (sugerir doença mais provável)
- [ ] Permitir avaliação de múltiplas doenças simultaneamente
- [ ] Adicionar pesos diferentes para sintomas distintivos

### **Para o Recommendation Engine**
- [ ] Sugerir exames baseado na doença mais provável
- [ ] Alertar para diagnósticos diferenciais importantes
- [ ] Recomendar encaminhamentos (ex: TB → Centro de Referência)

---

## 🎯 Casos de Teste Sugeridos

### **Caso 1: TB Clássica**
```
Sintomas: Tosse há 2 meses, suor noturno, perdeu 7kg
Exames: Raio-X com cavitação em ápice direito
Resultado Esperado: TB 95% (com baciloscopia+)
```

### **Caso 2: Pneumonia Bacteriana**
```
Sintomas: Febre 39°C há 3 dias, tosse com catarro verde, dor ao respirar
Exames: Raio-X com consolidação lobo inferior direito
Resultado Esperado: Pneumonia 95% (com cultura+)
```

### **Caso 3: Asma Alérgica**
```
Sintomas: Chiado há 1 ano, piora com poeira, tosse seca noturna
Exames: Espirometria com VEF1 70% → 88% após BD
Resultado Esperado: Asma 95% (com resposta terapêutica)
```

### **Caso 4: Ambíguo (TB vs Pneumonia)**
```
Sintomas: Tosse há 4 semanas, febre, perda de peso
Exames: Raio-X com infiltrado (pode ser ambos)
Resultado Esperado: TB 60%, Pneumonia 40% → Sugerir mais exames
```

### **Caso 5: Ambíguo (Pneumonia vs Asma)**
```
Sintomas: Tosse, dispneia, início recente
Exames: Raio-X normal
Resultado Esperado: Asma 50%, Pneumonia atípica 30% → Sugerir espirometria
```

---

## 📚 Referências Clínicas

### **Tuberculose**
- Duração típica: >3 semanas
- Padrão ouro: Cultura de BK
- Sensibilidade baciloscopia: 50-60%

### **Pneumonia**
- CURB-65 score para gravidade
- Padrão ouro: Cultura de escarro + hemocultura
- Tratamento empírico antes do resultado

### **Asma**
- Critérios GINA 2023
- Espirometria: VEF1/CVF <0.7 + reversibilidade ≥12%
- FeNO >50 ppb → alta probabilidade asma eosinofílica

---

**Esta matriz deve ser usada como guia para a implementação do sistema multi-doenças!** 📊
