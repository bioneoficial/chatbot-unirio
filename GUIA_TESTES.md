# 🧪 Guia de Testes - Sistema de Diagnóstico de TB

## ✅ Sistema Implementado com Sucesso!

Todos os módulos foram criados e integrados:
- ✅ Ontologia médica (sintomas, exames, regras)
- ✅ Banco de dados com sessões clínicas
- ✅ Extração de entidades (NLP)
- ✅ Motor de 5 regras de TB
- ✅ Sistema de recomendações
- ✅ Interface formatada WhatsApp
- ✅ Assistente médico orquestrador
- ✅ Integração completa no webhook

---

## 🚀 Como Testar

### 1. **Aguardar Deploy do Railway**

O Railway deve detectar as mudanças e fazer redeploy automaticamente.
Aguarde alguns minutos e acesse:
```
https://chatbot-unirio-production.up.railway.app/test
```

Você deve ver a mensagem de sucesso.

---

### 2. **Cenários de Teste no WhatsApp**

#### **Teste 1: Saudação**
```
Você: Oi

Bot: Olá, Dr(a)! 👨‍⚕️
     Sou seu assistente para diagnóstico de Tuberculose Pulmonar.
     Como posso ajudar?
     • Digite NOVO para avaliar um paciente
     • Digite AJUDA para ver comandos
     • Digite REGRAS para ver critérios diagnósticos
```

#### **Teste 2: Ver Regras**
```
Você: REGRAS

Bot: [Mostra as 5 regras de TB e combinações especiais]
```

#### **Teste 3: Caso Completo (95% de probabilidade)**
```
Você: NOVO

Bot: 📋 NOVO CASO
     Vamos iniciar a avaliação.
     Me conte sobre os sintomas do paciente...

Você: Paciente com tosse há 4 semanas, febre diária, emagreceu 5kg e suor noturno

Bot: ✅ Sintomas registrados:
     • Tosse: 4 semanas ✓
     • Febre diária ✓
     • Perda de peso ✓
     • Sudorese noturna ✓
     
     📊 REGRA 1 ATIVADA
     Probabilidade: 30%
     
     🔬 EXAMES DE IMAGEM
     O paciente realizou Raio-X ou TC de tórax?

Você: Sim, raio-x mostra condensação no ápice direito

Bot: 📊 ANÁLISE ATUALIZADA
     ✅ REGRA 1 - Sintomas clínicos
     ✅ REGRA 2 - Exames de imagem
     Probabilidade: 70%
     ⚠️ ALTA SUSPEITA CLÍNICA
     
     🧪 EXAMES LABORATORIAIS
     O paciente realizou baciloscopia, cultura, IGRA ou PPD?

Você: Baciloscopia positiva

Bot: 📊 RESULTADO FINAL
     ✅ REGRA 1 + REGRA 5 ATIVADAS
     Probabilidade de TB: 95%
     ⚠️ DIAGNÓSTICO ALTAMENTE PROVÁVEL
     
     ⚕️ RECOMENDAÇÕES
     🟣 CONDUTA
     • Iniciar esquema RHZE
       → Diagnóstico confirmado (95%)
       ⏰ Imediato
     
     • Notificar vigilância epidemiológica
       → Notificação compulsória
       ⏰ Até 24 horas
     
     Deseja SALVAR o caso ou CONTINUAR?

Você: SALVAR

Bot: ✅ CASO SALVO COM SUCESSO
     📋 ID do caso: 1
     📊 Probabilidade final: 95%
     📅 Data: 20/10/2025
     
     Digite NOVO para avaliar outro paciente.
```

#### **Teste 4: Caso Parcial (30%)**
```
Você: NOVO

Bot: ...

Você: Tosse há 1 mês, febre, perda de peso, suor noturno

Bot: [Sintomas registrados, REGRA 1 ativada - 30%]

Você: Ainda não fez exames

Bot: 📊 ANÁLISE ATUAL
     Probabilidade: 30%
     
     ⚕️ RECOMENDAÇÕES
     🟠 ALTA PRIORIDADE
     • Raio-X de tórax
       → Pode aumentar para 70%
       ⏰ Realizar em 48-72h
```

#### **Teste 5: Comandos Especiais**
```
Você: RESUMO
Bot: [Mostra resumo do caso atual]

Você: CANCELAR
Bot: ❌ Avaliação cancelada.

Você: AJUDA
Bot: [Mostra menu de comandos]
```

---

## 🔍 Verificações Pós-Deploy

### 1. **Verificar Logs do Railway**
- Acesse o Railway Dashboard
- Vá em "Deployments" > "View Logs"
- Procure por:
  - ✅ "Successfully initialized Database"
  - ✅ "Successfully initialized Medical Assistant"
  - ✅ "Medical Assistant initialized"

### 2. **Verificar Banco de Dados**
As tabelas devem ser criadas automaticamente:
- `sessions` - Sessões clínicas
- `clinical_cases` - Casos diagnósticos
- `symptoms_collected` - Sintomas coletados
- `exams_collected` - Exames coletados
- `decision_log` - Log de decisões

### 3. **Endpoint de Teste**
```bash
curl https://chatbot-unirio-production.up.railway.app/test
```

Deve retornar:
```json
{
  "status": "success",
  "message": "API está funcionando corretamente!",
  "endpoints": {
    "webhook": "/webhook (POST) - Recebe mensagens do Twilio",
    "status": "/status (POST) - Recebe atualizações de status",
    "test": "/test (GET) - Testa se está respondendo",
    "history": "/history/<phone_number> (GET) - Histórico"
  }
}
```

---

## 🐛 Possíveis Erros e Soluções

### Erro: "ModuleNotFoundError"
**Causa**: Falta instalar dependências
**Solução**: Já está no requirements.txt, Railway instalará automaticamente

### Erro: "Database locked"
**Causa**: SQLite não suporta múltiplas conexões simultâneas
**Solução**: Para produção, migrar para PostgreSQL (futuro)

### Erro: Bot não responde
**Causa**: Webhook não configurado ou erro na aplicação
**Solução**: 
1. Verificar logs do Railway
2. Verificar URL do webhook no Twilio
3. Testar endpoint /test

### Erro: "No module named 'ontology'"
**Causa**: Arquivo não foi enviado para o Railway
**Solução**: Verificar se o commit incluiu todos os arquivos (já foi feito)

---

## 📊 Monitoramento

### Ver histórico de conversas:
```
https://chatbot-unirio-production.up.railway.app/history/whatsapp:+5521995177140
```

### Ver logs de status:
```
https://chatbot-unirio-production.up.railway.app/status-log
```

### Ver estatísticas:
```
https://chatbot-unirio-production.up.railway.app/
```

---

## 🎯 Próximos Passos (Futuro)

1. **Testes com médicos reais** - Validar fluxo clínico
2. **Ajustes na linguagem** - Melhorar mensagens baseado em feedback
3. **Mais doenças** - Pneumonia, COVID-19, etc
4. **Interface web** - Dashboard para visualizar casos
5. **Integração com prontuário** - Exportar dados
6. **Machine Learning** - Melhorar NLP

---

## ✅ Checklist de Validação

- [ ] Deploy do Railway concluído sem erros
- [ ] Endpoint /test respondendo
- [ ] Bot responde a "Oi" no WhatsApp
- [ ] Comando REGRAS funciona
- [ ] Comando NOVO funciona
- [ ] Fluxo completo de diagnóstico funciona
- [ ] Probabilidades corretas (30%, 70%, 95%)
- [ ] Recomendações aparecem
- [ ] Comando SALVAR funciona
- [ ] Histórico é salvo no banco

---

## 📝 Notas Importantes

1. **Primeira mensagem pode demorar**: Railway hiberna apps, primeira requisição pode levar 30s
2. **Banco SQLite**: Adequado para MVP, migrar para PostgreSQL em produção
3. **Logs**: Sempre verificar logs para debug
4. **Sessões**: Expiram após 24h sem uso (comportamento padrão)

---

**Sistema pronto para testes! 🚀**

Qualquer dúvida ou erro, verifique os logs do Railway primeiro.
