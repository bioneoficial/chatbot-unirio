# 📚 Documentação Multi-Doenças: Guia de Navegação

## 🎯 Objetivo
Expansão do chatbot para diagnosticar **Tuberculose, Pneumonia e Asma**.

---

## 📂 Estrutura de Documentos

### **1. SUMARIO_EXECUTIVO_MULTI_DOENCAS.md** ⭐ **COMECE AQUI**
**Tamanho**: ~3000 palavras | **Tempo de leitura**: 10-15 min

**Conteúdo**:
- ✅ O que foi analisado
- 🎯 Principais descobertas
- ❓ 6 decisões críticas que você precisa tomar
- 📋 Próximos passos concretos
- 🎓 Recomendações finais

**Quando usar**: Primeiro documento a ler. Resume tudo e pede suas decisões.

---

### **2. ANALISE_MULTI_DOENCAS.md** 📊 **ANÁLISE TÉCNICA**
**Tamanho**: ~7000 palavras | **Tempo de leitura**: 25-30 min

**Conteúdo**:
- ✅ Estado atual completo do sistema TB
- 🆕 Regras detalhadas de Pneumonia (5 regras + combinações)
- 🆕 Regras detalhadas de Asma (5 regras + combinações)
- 🔍 Análise comparativa sintoma por sintoma
- ⚠️ Problemas de sobreposição (tosse, exames)
- 🏗️ Arquitetura proposta (Factory Pattern)
- ❓ 8 perguntas de design com opções A/B/C
- 📋 Gaps identificados no código atual

**Quando usar**: Referência técnica detalhada para implementação.

---

### **3. MATRIZ_DIFERENCIAL.md** 🔬 **DIAGNÓSTICO DIFERENCIAL**
**Tamanho**: ~6000 palavras | **Tempo de leitura**: 20-25 min

**Conteúdo**:
- 📊 Tabela comparativa TB vs Pneumonia vs Asma
- 🎯 Sintomas patognomônicos (distintivos) de cada doença
- ❓ Perguntas críticas para diferenciar doenças
- 📈 Fluxograma de decisão inicial
- 🧪 Exames distintivos por doença
- 💡 Score de probabilidade pré-teste (algoritmo)
- 🚨 Sinais de alerta para cada doença
- 🎓 5 casos de teste recomendados

**Quando usar**: Design do fluxo conversacional e lógica de decisão.

---

### **4. SINONIMOS_MULTI_DOENCAS.md** 📝 **DICIONÁRIO DE SINÔNIMOS**
**Tamanho**: ~5000 palavras | **Tempo de leitura**: 15-20 min

**Conteúdo**:
- ✅ Sinônimos completos de TB (já implementado)
- 🆕 180+ sinônimos para sintomas/exames de Pneumonia
- 🆕 150+ sinônimos para sintomas/exames de Asma
- 🔍 Padrões regex para valores numéricos
- 📊 Matriz de resultados de exames (positivo, negativo, alterado)
- 💡 Context-aware extraction (negações, intensidade)
- ✅ Checklist de validação de sinônimos

**Quando usar**: Implementação do Entity Extractor.

---

## 🚀 Fluxo de Trabalho Recomendado

```
1. Ler SUMARIO_EXECUTIVO_MULTI_DOENCAS.md (15 min)
   ↓
2. Responder 6 perguntas de decisão
   ↓
3. Ler ANALISE_MULTI_DOENCAS.md (30 min)
   ↓ (durante implementação)
4. Usar MATRIZ_DIFERENCIAL.md como referência
   ↓ (durante implementação)
5. Usar SINONIMOS_MULTI_DOENCAS.md para Entity Extractor
   ↓
6. Criar PLANO_IMPLEMENTACAO_MULTI_DOENCAS.md detalhado
   ↓
7. EXECUTAR implementação
```

---

## ❓ 6 Decisões Críticas (Resumo)

### **1. Seleção de Doença**
- 🅰️ Comando explícito (`NOVO TB`, `NOVO PNEUMONIA`) ← Recomendado
- 🅱️ Bot pergunta ao médico
- 🅒️ Bot sugere baseado em sintomas
- 🅓️ Avalia todas simultaneamente

### **2. Prioridade de Implementação**
- 🅰️ Pneumonia primeiro ← Recomendado
- 🅱️ Asma primeiro
- 🅒️ Ambas simultaneamente

### **3. Arquitetura**
- 🅰️ Arquivos separados por doença
- 🅱️ Factory Pattern ← Recomendado
- 🅒️ Classe única parametrizada

### **4. Banco de Dados**
- ✅ NÃO precisa mudanças (campo `disease_id` já existe)

### **5. Entity Extractor**
- ✅ Implementação direta com `disease` como parâmetro

### **6. Diferenciação de Tosse**
- 🅰️ Detecção automática
- 🅱️ Pergunta explícita
- 🅒️ Híbrido (detecta se possível, senão pergunta) ← Recomendado

---

## 📊 Comparação Rápida das 3 Doenças

| Aspecto | TB | Pneumonia | Asma |
|---------|-----|-----------|------|
| **Sintoma chave** | Suor noturno | Febre alta | Chiado |
| **Tipo de tosse** | Crônica (>3 sem) | Produtiva | Seca |
| **Evolução** | Lenta (meses) | Rápida (dias) | Episódica |
| **Exame confirmatório** | Baciloscopia/Cultura BK | Cultura bactérias | Espirometria |
| **Prob. máxima** | 95% (R1+R5) | 95% (R1+R5) | 95% (R1+R5) |

---

## 🎯 Estimativas

### **Tempo de Desenvolvimento**
- Refatoração: 2-3 dias
- Pneumonia: 2-3 dias
- Asma: 2-3 dias
- Testes integrados: 2 dias
- **TOTAL**: 8-11 dias

### **Linhas de Código**
- Refatoração: ~500 linhas
- Pneumonia: ~800 linhas
- Asma: ~800 linhas
- **TOTAL**: ~2100 linhas

### **Complexidade**
- Refatoração: ⭐⭐⭐ (média-alta)
- Cada doença: ⭐⭐ (média)
- **Risco geral**: 🟡 Médio (gerenciável)

---

## 🎓 Principais Insights da Análise

### ✅ **Boas Notícias**
1. Arquitetura atual é reutilizável
2. Banco de dados já suporta multi-doenças
3. Padrão estrutural idêntico (5 regras, mesmas probabilidades)
4. Código bem organizado (fácil refatorar)

### ⚠️ **Desafios**
1. **Tosse** está nas 3 doenças (tipos diferentes)
2. **Raio-X** usado em TB e Pneumonia (achados diferentes)
3. Entity Extractor precisa ser mais inteligente

### 🎯 **Soluções Propostas**
1. Factory Pattern para organização
2. Context-aware extraction para tosse
3. Sinônimos específicos por doença
4. Híbrido: detecção automática + perguntas quando necessário

---

## 📋 Status dos Documentos

| Documento | Status | Próxima Ação |
|-----------|--------|--------------|
| SUMARIO_EXECUTIVO | ✅ Completo | **Você ler e decidir** |
| ANALISE_MULTI_DOENCAS | ✅ Completo | Referência na implementação |
| MATRIZ_DIFERENCIAL | ✅ Completo | Referência no design do fluxo |
| SINONIMOS_MULTI_DOENCAS | ✅ Completo | Usar no Entity Extractor |
| PLANO_IMPLEMENTACAO_MULTI_DOENCAS | ⏳ Aguardando | Criar após decisões |
| Implementação | ⏳ Aguardando | Executar após plano |

---

## 🚦 Próximos Passos IMEDIATOS

1. ✅ Ler `SUMARIO_EXECUTIVO_MULTI_DOENCAS.md` (15 min)
2. ❓ Responder 6 perguntas de decisão
3. 💬 Discutir com time/especialistas (opcional)
4. 📝 Eu crio `PLANO_IMPLEMENTACAO_MULTI_DOENCAS.md` detalhado
5. 🚀 Começar implementação

---

## 📞 Contatos/Validações Necessárias

### **Validação Médica**
- [ ] Pneumologista revisar regras de Pneumonia
- [ ] Pneumologista revisar regras de Asma
- [ ] Validar sinônimos com médicos reais
- [ ] Testar com casos clínicos verdadeiros

### **Validação Técnica**
- [ ] Arquiteto revisar Factory Pattern proposto
- [ ] DBA confirmar estrutura do banco
- [ ] QA planejar casos de teste
- [ ] DevOps estimar impacto em infra

---

## 🎯 Perguntas Frequentes

### **P: Por que Factory Pattern?**
R: Escalável, clean code, fácil adicionar novas doenças no futuro.

### **P: Posso adicionar outras doenças depois?**
R: Sim! Com Factory Pattern, basta criar nova classe e registrar.

### **P: Vai quebrar o sistema atual de TB?**
R: Não, se refatorarmos com testes. TB continua funcionando igual.

### **P: Precisa mudar banco de dados?**
R: Não! Campo `disease_id` já existe.

### **P: Quanto tempo para implementar?**
R: 8-11 dias (refatoração + 2 doenças + testes).

### **P: Qual doença implementar primeiro?**
R: Pneumonia (mais similar a TB, menor risco).

---

## 📚 Recursos Adicionais

- **PLANO_IMPLEMENTACAO.md**: Plano original de TB (referência)
- **GUIA_TESTES.md**: Casos de teste de TB (atualizar para multi-doenças)
- **TROUBLESHOOTING.md**: Problemas conhecidos e soluções
- **ontology.py**: Estrutura atual de conhecimento médico
- **rules_engine.py**: Motor de regras atual (a refatorar)

---

## 🎉 Conclusão

**Tudo está analisado e documentado!**

Agora é só você:
1. Decidir as 6 questões
2. Eu crio o plano de implementação
3. Começamos a codar! 🚀

**Boa sorte! Qualquer dúvida, consulte os documentos específicos.** 💪
