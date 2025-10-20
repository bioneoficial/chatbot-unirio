# 🏗️ Plano de Implementação - Motor de Regras para Tuberculose Pulmonar

## 📋 Resumo Executivo

**Objetivo**: Desenvolver um assistente médico via WhatsApp com motor de regras para auxiliar no diagnóstico de Tuberculose Pulmonar durante consultas em tempo real.

**Características**:
- ✅ Interface híbrida (conversacional + botões)
- ✅ Contexto de uso: Durante consulta médica em tempo real
- ✅ Idioma: Português do Brasil
- ✅ Foco inicial: Apenas Tuberculose Pulmonar
- ✅ 5 Regras de diagnóstico com probabilidades (30% a 95%)

---

## 🎯 Arquitetura do Sistema

### Visão Geral

```
┌─────────────────────────────────────────────────────────┐
│              WhatsApp (Interface do Médico)             │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│              app.py (Flask + Twilio Webhook)            │
│  • Recebe mensagens do WhatsApp                         │
│  • Delega processamento para MedicalAssistant           │
│  • Retorna respostas formatadas                         │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│           medical_assistant.py (Orquestrador)           │
│  • Gerencia fluxo de conversação                        │
│  • Controla estados da sessão                           │
│  • Coordena todos os módulos                            │
└──┬──────────────┬──────────────┬───────────────┬────────┘
   │              │              │               │
   ▼              ▼              ▼               ▼
┌─────────┐  ┌──────────┐  ┌──────────┐  ┌─────────────┐
│Session  │  │Entity    │  │Rules     │  │Recommend    │
│Manager  │  │Extractor │  │Engine    │  │Engine       │
└────┬────┘  └─────┬────┘  └────┬─────┘  └──────┬──────┘
     │            │             │               │
     ▼            ▼             ▼               ▼
┌─────────────────────────────────────────────────────────┐
│                   database.py (SQLite)                  │
│  • Sessões clínicas                                     │
│  • Casos e diagnósticos                                 │
│  • Sintomas e exames coletados                          │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│           ontology.py (Estrutura de Conhecimento)       │
│  • Definições de sintomas                               │
│  • Tipos de exames                                      │
│  • Regras de diagnóstico                                │
└─────────────────────────────────────────────────────────┘
```

---

## 📦 Módulos a Implementar

### FASE 1: Fundação
1. **ontology.py** - Estrutura de conhecimento médico
2. **database.py** - Novas tabelas para sessões e casos
3. **session_manager.py** - Gerenciamento de estados

### FASE 2: Inteligência
4. **entity_extractor.py** - Extração de sintomas/exames
5. **rules_engine.py** - Motor de 5 regras de TB

### FASE 3: Lógica de Negócio
6. **recommendation_engine.py** - Sistema de sugestões
7. **whatsapp_interface.py** - Formatação de mensagens

### FASE 4: Orquestração
8. **medical_assistant.py** - Orquestrador principal
9. **app.py** - Integração no webhook

### FASE 5: Testes
10. Testes e validação completa

---

## 📊 Regras de Tuberculose Pulmonar

### Regra 1 (30%) - Sintomas Clínicos
- Tosse > 3 semanas
- Febre diária
- Perda de peso
- Sudorese noturna
(TODOS os sintomas necessários)

### Regra 2 (40%) - Exames de Imagem
- Raio-X com condensação/derrame OU
- TC com achados sugestivos
(PELO MENOS UM)

### Regra 3 (40%) - IGRA Positivo

### Regra 4 (40%) - PPD Positivo

### Regra 5 (80%) - Confirmatório
- Cultura de escarro positiva OU
- Baciloscopia positiva
(PELO MENOS UM)

### Combinações Especiais
- R1 + R2 = 70%
- R1 + R3 = 70%
- R1 + R4 = 70%
- R1 + R5 = 95%

---

## 📈 Estimativa

**Total**: 15-17 dias de desenvolvimento
**Status**: 🟢 EM IMPLEMENTAÇÃO
