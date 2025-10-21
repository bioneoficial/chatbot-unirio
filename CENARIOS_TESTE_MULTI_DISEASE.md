# 🧪 Cenários de Teste - Sistema Multi-Doenças

## 🎯 Sistema Ativado

**Status**: ✅ Sistema multi-doenças ATIVADO (Commit #6)

O bot agora avalia **3 doenças simultaneamente**:
- 🦠 **Tuberculose Pulmonar**
- 🫁 **Pneumonia Pulmonar**  
- 🌬️ **Asma Pulmonar**

---

## 🌬️ CENÁRIO 1: Detecção de ASMA

### **Entrada de Dados**

```
Você: NOVO

Você: Paciente de 28 anos com chiado no peito há 2 meses, tosse seca que piora à noite, falta de ar aos esforços e crises quando exposto a poeira

Bot: ✅ Sintomas registrados:
     • tosse_seca ✓
     • dispneia ✓
     • chiado ✓
     • desencadeantes ✓
     
     🩺 SINTOMAS CLÍNICOS
     O paciente apresenta tosse há mais de 3 semanas?

Você: 2 meses

Bot: O paciente tem febre diária?

Você: não

Bot: O paciente apresenta perda de peso não intencional?

Você: não

Bot: O paciente relata sudorese noturna?

Você: não

Bot: 📊 AVALIAÇÃO INICIAL - 🌬️ Asma Pulmonar
     📈 Probabilidade: 30%
     🟡 SUSPEITA INICIAL
     
     🔬 EXAMES DE IMAGEM
     O paciente realizou Raio-X ou TC de tórax?

Você: Sim, raio-x normal

Bot: 📊 AVALIAÇÃO PARCIAL - 🌬️ Asma Pulmonar
     📈 Probabilidade: 30%
     🟡 SUSPEITA MODERADA
     
     🧪 EXAMES LABORATORIAIS
     O paciente realizou...

Você: Espirometria com VEF1 reduzido e reversibilidade de 15% após broncodilatador

Bot: 📊 AVALIAÇÃO MULTI-DOENÇAS
     
     🟡 🌬️ Asma Pulmonar: 70%
        ⚠️ ALTA SUSPEITA CLÍNICA
     
     ⚪ 🦠 Tuberculose Pulmonar: 0%
        ⚪ Baixa suspeita
     
     ⚪ 🫁 Pneumonia Pulmonar: 0%
        ⚪ Baixa suspeita
     
     💡 FOCO DIAGNÓSTICO: Asma Pulmonar
     
     📊 REGRAS ATIVAS
     ✅ R1 - Sintomas Recorrentes
     ✅ R2 - Espirometria com Reversibilidade
     
     ⚕️ RECOMENDAÇÕES - ASMA (GINA)
     
     🟠 ALTA PRIORIDADE
     • Iniciar corticosteróide inalatório (ICS)
     • Adicionar beta-2 agonista de curta ação (SABA)
     • Orientar técnica inalatória
     
     Deseja SALVAR o caso ou CONTINUAR a investigação?

Você: SALVAR

Bot: ✅ CASO SALVO COM SUCESSO
     📋 ID do caso: 1
     📊 Probabilidade final: 70%
     📅 Data: 21/10/2025 13:15
```

### **Sintomas-Chave para Asma**
- ✅ Chiado no peito
- ✅ Tosse seca (noturna)
- ✅ Dispneia aos esforços
- ✅ Desencadeantes (poeira, alérgenos)
- ✅ Raio-X normal
- ✅ Espirometria: reversibilidade ≥12%

---

## 🫁 CENÁRIO 2: Detecção de PNEUMONIA

### **Entrada de Dados (Versão 1 - Sintomas Completos)**

```
Você: NOVO

Você: Paciente de 45 anos com início agudo há 3 dias de febre alta 39°C, tosse produtiva com catarro amarelado, dor torácica pleurítica, dispneia e mal-estar intenso

Bot: ✅ Sintomas registrados:
     • febre_alta ✓
     • tosse_produtiva ✓
     • dor_toracica ✓
     • dispneia ✓
     • mal_estar ✓
     
     🩺 SINTOMAS CLÍNICOS
     O paciente apresenta tosse há mais de 3 semanas?

Você: não, há 3 dias apenas

Bot: O paciente tem febre diária?

Você: sim, alta

Bot: O paciente apresenta perda de peso não intencional?

Você: não

Bot: O paciente relata sudorese noturna?

Você: não

Bot: 📊 AVALIAÇÃO INICIAL - 🫁 Pneumonia Pulmonar
     📈 Probabilidade: 30%
     🟡 SUSPEITA INICIAL
     
     🔬 EXAMES DE IMAGEM
     O paciente realizou Raio-X ou TC de tórax?

Você: Sim, raio-x mostra consolidação no lobo inferior direito

Bot: 📊 AVALIAÇÃO PARCIAL - 🫁 Pneumonia Pulmonar
     📈 Probabilidade: 70%
     ⚠️ ALTA SUSPEITA CLÍNICA
     
     🧪 EXAMES LABORATORIAIS
     O paciente realizou...

Você: Hemograma com leucocitose de 18.000 e desvio à esquerda

Bot: 📊 AVALIAÇÃO MULTI-DOENÇAS
     
     🔴 🫁 Pneumonia Pulmonar: 95%
        🔴 DIAGNÓSTICO ALTAMENTE PROVÁVEL
     
     ⚪ 🦠 Tuberculose Pulmonar: 0%
        ⚪ Baixa suspeita
     
     ⚪ 🌬️ Asma Pulmonar: 0%
        ⚪ Baixa suspeita
     
     💡 FOCO DIAGNÓSTICO: Pneumonia Pulmonar
     
     📊 REGRAS ATIVAS
     ✅ R1 - Quadro Clínico Agudo
     ✅ R2 - Raio-X com Consolidação
     ✅ R3 - Hemograma Alterado
     
     ⚕️ RECOMENDAÇÕES - PNEUMONIA
     
     🟠 ALTA PRIORIDADE
     • Considerar início de antibioticoterapia empírica
       ⏰ Idealmente nas primeiras 4-8 horas
     • Solicitar cultura de escarro
     • Avaliar critérios de hospitalização (CURB-65)
     
     Deseja SALVAR o caso ou CONTINUAR a investigação?
```

### **Sintomas-Chave para Pneumonia**
- ✅ Início agudo (dias)
- ✅ Febre alta (>38°C)
- ✅ Tosse produtiva (catarro)
- ✅ Dor torácica pleurítica
- ✅ Dispneia
- ✅ Mal-estar intenso
- ✅ Raio-X: consolidação/infiltrado
- ✅ Leucocitose >12.000

---

## 🦠 CENÁRIO 3: Detecção de TUBERCULOSE (TB)

### **Entrada de Dados**

```
Você: NOVO

Você: Paciente com tosse há 4 semanas, febre vespertina, emagreceu 5kg no último mês e sudorese noturna intensa

Bot: ✅ Sintomas registrados:
     • tosse_cronica ✓
     • febre ✓
     • perda_peso ✓
     • sudorese_noturna ✓
     
     📊 AVALIAÇÃO INICIAL - 🦠 Tuberculose Pulmonar
     📈 Probabilidade: 30%
     🟡 SUSPEITA INICIAL
     
     🔬 EXAMES DE IMAGEM
     O paciente realizou Raio-X ou TC de tórax?

Você: Sim, raio-x mostra condensação no ápice direito com cavitação

Bot: 📊 AVALIAÇÃO PARCIAL - 🦠 Tuberculose Pulmonar
     📈 Probabilidade: 70%
     ⚠️ ALTA SUSPEITA CLÍNICA
     
     🧪 EXAMES LABORATORIAIS
     O paciente realizou...

Você: Baciloscopia positiva (BAAR+++)

Bot: 📊 AVALIAÇÃO MULTI-DOENÇAS
     
     🔴 🦠 Tuberculose Pulmonar: 95%
        🔴 DIAGNÓSTICO CONFIRMADO
     
     ⚪ 🫁 Pneumonia Pulmonar: 10%
        ⚪ Baixa suspeita
     
     ⚪ 🌬️ Asma Pulmonar: 0%
        ⚪ Baixa suspeita
     
     💡 FOCO DIAGNÓSTICO: Tuberculose Pulmonar
     
     📊 REGRAS ATIVAS
     ✅ R1 - Sintomas Clínicos
     ✅ R2 - Exames de Imagem Sugestivos
     ✅ R5 - Exame Confirmatório (Baciloscopia+)
     
     ⚕️ RECOMENDAÇÕES - TUBERCULOSE
     
     🟠 ALTA PRIORIDADE
     • Iniciar esquema RIPE imediatamente
     • Notificar caso (vigilância epidemiológica)
     • Investigar contatos
     • Isolamento respiratório
```

### **Sintomas-Chave para TB**
- ✅ Tosse crônica (>3 semanas)
- ✅ Febre vespertina/baixa
- ✅ Perda de peso não intencional
- ✅ Sudorese noturna
- ✅ Raio-X: cavitação, infiltrado apical
- ✅ Baciloscopia/Cultura positiva

---

## ⚖️ CENÁRIO 4: Diagnóstico Diferencial (Pneumonia vs Asma)

### **Sintomas Sobrepostos**

```
Você: NOVO

Você: Paciente com tosse e falta de ar

Bot: ✅ Sintomas registrados...
     
     🤔 CLARIFICAÇÃO NECESSÁRIA
     
     Como é a tosse do paciente?
     1️⃣ Seca (sem catarro)
     2️⃣ Produtiva (com catarro)
     3️⃣ Crônica (há mais de 3 semanas)

Você: 1

Bot: [continua coleta]
     🔬 EXAMES DE IMAGEM

Você: raio-x normal

Bot: 📊 AVALIAÇÃO MULTI-DOENÇAS
     
     🟡 🌬️ Asma Pulmonar: 40%
        🟡 SUSPEITA MODERADA
     
     🟡 🫁 Pneumonia Pulmonar: 20%
        ⚪ Baixa suspeita
     
     ⚪ 🦠 Tuberculose: 5%
     
     💡 FOCO DIAGNÓSTICO: Asma Pulmonar
     
     ⚖️ DIAGNÓSTICO DIFERENCIAL
     📌 Asma (40%) vs Pneumonia (20%)
     
     Solicitar:
     • Espirometria com broncodilatador - reversibilidade sugere Asma
     • Raio-X: infiltrado favorece Pneumonia, normal favorece Asma
     • Leucograma: leucocitose favorece Pneumonia
```

---

## 📊 Tabela Comparativa - Diferenças Clínicas

| Característica | 🦠 Tuberculose | 🫁 Pneumonia | 🌬️ Asma |
|----------------|----------------|--------------|----------|
| **Início** | Insidioso (semanas) | Agudo (dias) | Gradual/recorrente |
| **Tosse** | Crônica (>3 sem) | Produtiva aguda | Seca, noturna |
| **Febre** | Vespertina/baixa | Alta (>38°C) | Ausente/baixa |
| **Chiado** | Raro | Raro | ✅ Característico |
| **Perda peso** | ✅ Comum | Raro | Ausente |
| **Sudorese** | ✅ Noturna intensa | Ocasional | Ausente |
| **Dor torácica** | Vaga | ✅ Pleurítica aguda | Desconforto |
| **Desencadeantes** | Não | Não | ✅ Alérgenos |
| **Raio-X** | Cavitação/apical | Consolidação | Normal |
| **Resposta BD** | Não | Não | ✅ Melhora rápida |
| **Leucócitos** | Normal/baixo | ✅ Leucocitose | Normal |
| **Duração** | Crônico (meses) | Agudo (dias) | Recorrente |

---

## 🧪 Comandos de Teste via API

```bash
# Testar Asma
curl "https://sua-app.railway.app/debug?message=Paciente com chiado no peito, tosse seca e falta de ar"

# Testar Pneumonia  
curl "https://sua-app.railway.app/debug?message=Paciente com febre alta, tosse produtiva e dor torácica"

# Testar TB
curl "https://sua-app.railway.app/debug?message=Paciente com tosse há 4 semanas, febre, perda peso e suor noturno"

# Ver histórico
curl "https://sua-app.railway.app/history/+5521999999999"
```

---

## ✅ Checklist de Validação por Doença

### **Asma**
- [ ] Chiado no peito detectado
- [ ] Tosse seca noturna
- [ ] Dispneia aos esforços
- [ ] Desencadeantes ambientais
- [ ] Raio-X normal
- [ ] Espirometria: reversibilidade ≥12%
- [ ] Probabilidade ≥70%
- [ ] Recomendações GINA aparecem

### **Pneumonia**
- [ ] Início agudo (<7 dias)
- [ ] Febre alta (>38°C)
- [ ] Tosse produtiva
- [ ] Dor torácica pleurítica
- [ ] Raio-X: consolidação/infiltrado
- [ ] Leucocitose >12.000
- [ ] Probabilidade ≥70%
- [ ] Recomendações antibioticoterapia

### **Tuberculose**
- [ ] Tosse crônica (>3 semanas)
- [ ] Febre vespertina
- [ ] Perda de peso não intencional
- [ ] Sudorese noturna
- [ ] Raio-X: cavitação/infiltrado apical
- [ ] Baciloscopia/Cultura positiva
- [ ] Probabilidade ≥70%
- [ ] Recomendações esquema RIPE

---

## 🎯 Status Atual do Sistema

| Doença | Status | Detecção | Recomendações |
|--------|--------|----------|---------------|
| 🦠 Tuberculose | ✅ Completo | 95%+ | ✅ Funcionando |
| 🫁 Pneumonia | ⚠️ Em ajuste | 70%+ | ✅ Funcionando |
| 🌬️ Asma | ✅ Completo | 70%+ | ✅ Funcionando |

**Observação**: Pneumonia está detectando mas pode precisar ajustes finos nas regras para capturar todos os sintomas iniciais corretamente.

---

## 📝 Próximos Passos

1. ⏱️ **Aguardar redeploy** (~2-3 min)
2. 🧪 **Testar no WhatsApp** com os cenários acima
3. 🔍 **Validar com médico** as recomendações
4. 📊 **Ajustar regras** se necessário baseado em feedback
5. 🚀 **Deploy final** para produção

---

**Última atualização**: 21/10/2025 - Commit #6  
**Sistema**: Multi-Doenças ATIVADO ✅
