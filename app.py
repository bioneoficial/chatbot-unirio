import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_from_directory
from assistente_medico import AssistenteMedico
from banco_dados import BancoDados
from humanizador_respostas import get_humanizador
from dotenv import load_dotenv
import requests

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log')
    ]
)
logger = logging.getLogger(__name__)

load_dotenv()

app = Flask(__name__, static_folder='.', static_url_path='')

try:
    banco = BancoDados()
    logger.info("Banco de dados inicializado com sucesso")
except Exception as e:
    logger.error(f"Falha ao inicializar banco de dados: {str(e)}")
    raise

try:
    assistente = AssistenteMedico(banco=banco)
    logger.info("Assistente médico inicializado com sucesso")
except Exception as e:
    logger.error(f"Falha ao inicializar assistente médico: {str(e)}")
    raise

# Inicializa humanizador LLM (usa Gemini para tornar respostas mais naturais)
humanizador = get_humanizador()
logger.info("Humanizador de respostas inicializado")

def _handle_incoming_text(remetente, texto_mensagem, id_mensagem, canal):
    banco.save_message(remetente, 'entrada', texto_mensagem, id_mensagem, 'recebido')
    logger.info("🧠 Processando mensagem com assistente médico...")
    
    # 1. Obter resposta bruta do motor de regras
    texto_resposta_bruta = assistente.process_message(remetente, texto_mensagem, canal)
    logger.info(f"🔍 Resposta bruta ({len(texto_resposta_bruta)} chars): {texto_resposta_bruta[:100]}...")
    
    # 2. Humanizar resposta usando LLM (Gemini)
    logger.info("🤖 Humanizando resposta com LLM...")
    texto_resposta = humanizador.humanizar(
        canal=canal,
        mensagem_usuario=texto_mensagem,
        resposta_bruta=texto_resposta_bruta
    )
    logger.info(f"✨ Resposta humanizada ({len(texto_resposta)} chars): {texto_resposta[:100]}...")
    
    # 3. Truncar se necessário
    tamanho_maximo_resposta = 1600
    if len(texto_resposta) > tamanho_maximo_resposta:
        logger.warning(f"⚠️ Resposta muito longa ({len(texto_resposta)} caracteres), truncando para {tamanho_maximo_resposta}")
        texto_resposta = texto_resposta[:tamanho_maximo_resposta-50] + "\n\n...(mensagem truncada)"
    
    # 4. Salvar e retornar
    banco.save_message(remetente, 'saida', texto_resposta, status='enviado')
    logger.info(f"📤 Enviando resposta para {remetente} via {canal}")
    return texto_resposta

@app.route('/')
def indice():
    try:
        return send_from_directory('.', 'web_chat.html')
    except Exception as e:
        logger.error(f"Erro ao servir web_chat.html: {str(e)}")
        return "<h1>Erro na Interface do Chat</h1><p>Verifique os logs para detalhes</p>", 500

@app.route('/webhook', methods=['POST'])
@app.route('/web/webhook', methods=['POST'])
def webhook_web():
    try:
        logger.info("📩 Mensagem do chat web recebida")
        
        dados_requisicao = request.get_json()
        logger.info(f"🔍 Dados brutos do webhook: {dados_requisicao}")
        
        if not dados_requisicao:
            logger.error("❌ Nenhum dado recebido no webhook")
            return jsonify({'erro': 'Nenhum dado recebido'}), 400
        
        if 'resultados' in dados_requisicao and len(dados_requisicao['resultados']) > 0:
            resultado = dados_requisicao['resultados'][0]
            
            remetente = resultado.get('from', 'usuario_web')
            texto_mensagem = resultado.get('message', {}).get('text', '')
            id_mensagem = resultado.get('messageId', f'web_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
            
            logger.info(f"📩 Mensagem web de {remetente}: {texto_mensagem}")
            logger.info(f"📝 ID da mensagem: {id_mensagem}")
            
            if not texto_mensagem:
                logger.warning("⚠️ Nenhum texto de mensagem encontrado")
                return jsonify({'erro': 'Nenhum texto de mensagem'}), 400
            
            texto_resposta = _handle_incoming_text(remetente, texto_mensagem, id_mensagem, 'web')
            
            return jsonify({
                'status': 'recebido',
                'mensagem': texto_resposta,
                'idMensagem': f'web_resposta_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'timestamp': datetime.now().isoformat()
            }), 200
            
        else:
            logger.error(f"❌ Formato de webhook inválido: {list(dados_requisicao.keys())}")
            return jsonify({'erro': 'Formato de webhook inválido'}), 400
            
    except Exception as e:
        logger.error(f"❌ Erro ao processar webhook: {str(e)}", exc_info=True)
        return jsonify({'erro': 'Erro interno do servidor'}), 500

@app.route('/telegram/webhook', methods=['POST'])
def telegram_webhook():
    try:
        dados = request.get_json()
        logger.info(f"� Update do Telegram recebido: {dados}")
        if not dados:
            return jsonify({'ok': False, 'erro': 'Nenhum dado recebido'}), 400
        mensagem = dados.get('message') or dados.get('edited_message')
        if not mensagem:
            logger.warning("⚠️ Nenhuma mensagem encontrada no update do Telegram")
            return jsonify({'ok': True}), 200
        chat = mensagem.get('chat', {})
        chat_id = chat.get('id')
        texto_mensagem = mensagem.get('text', '')
        id_mensagem = f"telegram_{mensagem.get('message_id', datetime.now().strftime('%Y%m%d_%H%M%S'))}"
        if not chat_id or not texto_mensagem:
            logger.warning("⚠️ Update do Telegram sem chat_id ou texto")
            return jsonify({'ok': True}), 200
        remetente = f"telegram_{chat_id}"
        texto_resposta = _handle_incoming_text(remetente, texto_mensagem, id_mensagem, 'telegram')
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        if not bot_token:
            logger.error("❌ TELEGRAM_BOT_TOKEN não configurado")
        else:
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            payload = {
                'chat_id': chat_id,
                'text': texto_resposta
            }
            try:
                resposta_telegram = requests.post(url, json=payload, timeout=5)
                if not resposta_telegram.ok:
                    logger.error(f"❌ Erro ao enviar mensagem para Telegram: {resposta_telegram.status_code} {resposta_telegram.text}")
            except Exception as e:
                logger.error(f"❌ Exceção ao enviar mensagem para Telegram: {str(e)}", exc_info=True)
        return jsonify({'ok': True}), 200
    except Exception as e:
        logger.error(f"❌ Erro ao processar webhook do Telegram: {str(e)}", exc_info=True)
        return jsonify({'ok': False, 'erro': 'Erro interno do servidor'}), 500

@app.route('/whatsapp/webhook', methods=['POST'])
def whatsapp_webhook():
    try:
        dados = request.get_json(silent=True) or {}
        logger.info(f"📩 Webhook do WhatsApp recebido: {dados}")
        entrada = None
        try:
            entradas = dados.get('entry', [])
            if entradas:
                changes = entradas[0].get('changes', [])
                if changes:
                    valor = changes[0].get('value', {})
                    mensagens = valor.get('messages', [])
                    if mensagens:
                        entrada = mensagens[0]
        except Exception:
            entrada = None
        if not entrada:
            logger.warning("⚠️ Nenhuma mensagem encontrada no webhook do WhatsApp")
            return jsonify({'status': 'ignorado'}), 200
        remetente = entrada.get('from')
        texto_mensagem = ''
        if 'text' in entrada:
            texto_mensagem = entrada.get('text', {}).get('body', '')
        elif 'button' in entrada:
            texto_mensagem = entrada.get('button', {}).get('text', '')
        id_mensagem = entrada.get('id', f"whatsapp_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        if not remetente or not texto_mensagem:
            logger.warning("⚠️ Webhook do WhatsApp sem remetente ou texto")
            return jsonify({'status': 'ignorado'}), 200
        texto_resposta = _handle_incoming_text(remetente, texto_mensagem, id_mensagem, 'whatsapp')
        return jsonify({'status': 'recebido', 'mensagem': texto_resposta}), 200
    except Exception as e:
        logger.error(f"❌ Erro ao processar webhook do WhatsApp: {str(e)}", exc_info=True)
        return jsonify({'erro': 'Erro interno do servidor'}), 500

@app.route('/status', methods=['POST'])
def status():
    try:
        logger.info("📊 Atualização de status recebida")
        dados_requisicao = request.get_json()
        logger.info(f"🔍 Dados de status: {dados_requisicao}")
        
        return jsonify({'status': 'recebido'}), 200
        
    except Exception as e:
        logger.error(f"❌ Erro ao processar status: {str(e)}", exc_info=True)
        return jsonify({'erro': 'Erro interno do servidor'}), 500

@app.route('/health', methods=['GET'])
def saude():
    try:
        status_banco_dados = 'OK'  # BancoDados não tem método de verificação, mas está funcionando
        status_llm = 'OK' if humanizador.llm_client.is_configured else 'NÃO CONFIGURADO (usando fallback)'
        
        return jsonify({
            'status': 'saudavel',
            'timestamp': datetime.now().isoformat(),
            'banco_dados': status_banco_dados,
            'assistente_medico': 'OK',
            'humanizador_llm': status_llm
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Falha na verificação de saúde: {str(e)}")
        return jsonify({
            'status': 'nao_saudavel',
            'erro': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/debug', methods=['GET'])
def depurar():
    try:
        mensagens_recentes = []  # Método não implementado ainda
        return jsonify({
            'status': 'informacoes_depuracao',
            'timestamp': datetime.now().isoformat(),
            'ambiente': os.getenv('AMBIENTE_FLASK', 'desenvolvimento'),
            'mensagens_recentes': mensagens_recentes,
            'endpoints': {
                '/': 'Interface web do chat',
                '/web/webhook': 'Processamento de mensagens web (POST)',
                '/webhook': 'Alias para /web/webhook (POST)',
                '/telegram/webhook': 'Webhook do Telegram (POST)',
                '/whatsapp/webhook': 'Webhook do WhatsApp (POST)',
                '/status': 'Atualizacoes de status (POST)',
                '/health': 'Verificacao de saude (GET)',
                '/debug': 'Informacoes de depuracao (GET)'
            }
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Falha no endpoint de depuração: {str(e)}")
        return jsonify({'erro': str(e)}), 500

if __name__ == '__main__':
    porta = int(os.getenv('PORTA', 5000))
    host = os.getenv('HOST', '0.0.0.0')
    debug = os.getenv('AMBIENTE_FLASK', 'desenvolvimento') == 'desenvolvimento'
    
    logger.info(f"🚀 Iniciando Chat Bot Web em {host}:{porta}")
    logger.info(f"📱 Interface web: http://localhost:{porta}")
    logger.info(f"🔗 Endpoint webhook web: http://localhost:{porta}/web/webhook")
    logger.info(f"🔗 Endpoint webhook Telegram: http://localhost:{porta}/telegram/webhook")
    logger.info(f"🔗 Endpoint webhook WhatsApp: http://localhost:{porta}/whatsapp/webhook")
    
    app.run(host=host, port=porta, debug=debug)
