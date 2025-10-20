# Guia de Troubleshooting - Chatbot WhatsApp

## ⚠️ Problema CRÍTICO RESOLVIDO: Probabilidade Errada (70% em vez de 95%)

### Sintomas:
```
✅ R1 - Sintomas Clínicos
✅ R2 - Exames de Imagem
✅ R5 - Exame Confirmatório (Baciloscopia POSITIVA!)

Probabilidade: 70%  ← ERRADO! Deveria ser 95%
```

### Causa:
Bug no `rules_engine.py` - verificava combinações na ordem do dicionário:
1. Checava R1+R2 (70%) primeiro → encontrava subset → retornava 70%
2. Nunca chegava a verificar R1+R5 (95%)!

### Solução APLICADA (commit 1f95e4f):
Ordenar combinações por **maior probabilidade primeiro**:
```python
sorted_combos = sorted(self.special_combinations.items(), 
                      key=lambda x: x[1], reverse=True)
```

✅ **CORRIGIDO!** Agora retorna 95% corretamente.

---

## ⚠️ Problema CRÍTICO RESOLVIDO: "INICIO is not a valid SessionState"

### Sintomas:
```
ValueError: 'INICIO' is not a valid SessionState
```

### Causa:
Bug corrigido em commit d7e9740. Sessões criadas antes da correção têm estado inválido.

### Solução IMEDIATA:

**No Railway, execute via console ou espere o redeploy:**

O redeploy automático já está acontecendo. As **novas sessões** funcionarão corretamente.

**Para limpar sessões antigas** (opcional):
```python
# Conectar ao banco e corrigir
import sqlite3
conn = sqlite3.connect('chatbot.db')
cursor = conn.cursor()
cursor.execute("UPDATE sessions SET state = 'inicio' WHERE state = 'INICIO'")
conn.commit()
conn.close()
```

**OU simplesmente:**
- Digite `CANCELAR` no WhatsApp
- Digite `NOVO` para criar nova sessão (agora funciona!)

---

## 🔄 Problema: Bot não responde a algumas mensagens

### Sintomas:
- Mensagem é enviada
- Aparece "entregue" e "lida" no WhatsApp
- Mas bot não responde
- Não há logs da mensagem no Railway

### Possíveis Causas:

#### 1. **Timeout/Cold Start do Railway**
Após ~10min de inatividade, Railway hiberna o app. Primeira mensagem pode demorar 30-60s.

**Solução**: Aguarde 1 minuto e envie novamente.

#### 2. **Mensagem chegou mas não foi processada**
Verifique logs do Railway:
- Se não há log `📩 Received message` → Twilio não enviou
- Se há log mas para aí → Erro no processamento

**Solução**: 
- Tente `CANCELAR` e depois `NOVO`
- Ou aguarde 1 minuto

#### 3. **Estado inconsistente da sessão**
Sessão pode estar em estado inválido.

**Solução**:
```
Você: CANCELAR
Aguarde 5 segundos
Você: NOVO
```

---

## Problema: Mensagens não chegam no WhatsApp

### Sintomas:
- O histórico mostra que as mensagens foram "enviadas" (status: "sent")
- As mensagens aparecem no banco de dados
- Mas as respostas não chegam no WhatsApp do usuário

### Possíveis Causas e Soluções:

#### 1. **Twilio WhatsApp Sandbox não configurado corretamente**

**Como verificar:**
1. Acesse o [Twilio Console](https://console.twilio.com/us1/develop/sms/try-it-out/whatsapp-learn)
2. Vá em **Messaging** > **Try it out** > **Send a WhatsApp message**
3. Verifique se você:
   - Enviou a mensagem de ativação (ex: "join avoid-upon") para o número do Twilio
   - O sandbox está ativo

**Solução:**
- Envie novamente a mensagem de JOIN para o número do Twilio WhatsApp
- Exemplo: `join worried-mountain` para `+1 415 523 8886`

---

#### 2. **Webhook URL não configurada corretamente**

**Como verificar:**
1. Acesse: [Twilio Console > WhatsApp Sandbox Settings](https://console.twilio.com/us1/develop/sms/settings/whatsapp-sandbox)
2. Verifique:
   - **When a message comes in**: `https://chatbot-unirio-production.up.railway.app/webhook` (POST)
   - **Status callback URL**: `https://chatbot-unirio-production.up.railway.app/status` (POST)

---

#### 3. **Verificar logs de status do Twilio**

**Novo endpoint criado:**
```
GET https://chatbot-unirio-production.up.railway.app/status-log
```

Este endpoint mostra se o Twilio está reportando algum erro ao tentar enviar as mensagens.

**Possíveis status:**
- `queued` - Mensagem na fila
- `sending` - Enviando
- `sent` - Enviada ao Twilio
- `delivered` - Entregue ao destinatário ✅
- `failed` - Falhou ❌
- `undelivered` - Não entregue ❌

---

#### 4. **Verificar logs do Railway**

1. Acesse seu projeto no [Railway](https://railway.app)
2. Clique em **Deployments** > **View Logs**
3. Procure por:
   - ✅ "Response sent to..." - Bot respondeu
   - 📊 "Status update for..." - Twilio enviou status
   - ❌ "Error..." - Erros

---

#### 5. **Twilio Console - Message Logs**

1. Acesse: [Twilio Console > Monitor > Logs > Messaging](https://console.twilio.com/us1/monitor/logs/messaging)
2. Procure pelas mensagens enviadas recentemente
3. Verifique o status e mensagens de erro

---

## Checklist de Diagnóstico

Execute os seguintes passos em ordem:

- [ ] **1.** Verificar se o sandbox está ativo
- [ ] **2.** Verificar se você enviou a mensagem de JOIN
- [ ] **3.** Verificar a configuração do webhook no Twilio
- [ ] **4.** Acessar `/status-log` para ver erros
- [ ] **5.** Verificar logs do Railway
- [ ] **6.** Verificar logs do Twilio Console

---

## Endpoints Úteis para Debug

```bash
# Testar se a API está funcionando
GET https://chatbot-unirio-production.up.railway.app/test

# Ver estatísticas gerais
GET https://chatbot-unirio-production.up.railway.app/

# Ver histórico de conversas
GET https://chatbot-unirio-production.up.railway.app/history/whatsapp:+5521995177140

# Ver logs de status das mensagens (NOVO!)
GET https://chatbot-unirio-production.up.railway.app/status-log
```

---

## Testando Manualmente

Se quiser testar o envio de mensagens via código:

```python
from twilio.rest import Client

account_sid = 'seu_account_sid'
auth_token = 'seu_auth_token'
client = Client(account_sid, auth_token)

message = client.messages.create(
    from_='whatsapp:+14155238886',  # Número do Twilio
    body='Teste de mensagem',
    to='whatsapp:+5521995177140'  # Seu número
)

print(f"Status: {message.status}")
print(f"SID: {message.sid}")
```

---

## Próximos Passos

Depois de resolver o problema de entrega:

1. ✅ Configurar autenticação para endpoints sensíveis
2. ✅ Implementar rate limiting
3. ✅ Adicionar sistema de ontologia médica
4. ✅ Implementar sistema de regras
5. ✅ Adicionar testes automatizados
