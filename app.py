import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_from_directory
from assistente_medico import AssistenteMedico
from banco_dados import BancoDados
from dotenv import load_dotenv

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

@app.route('/')
def indice():
    try:
        return send_from_directory('.', 'web_chat.html')
    except Exception as e:
        logger.error(f"Erro ao servir web_chat.html: {str(e)}")
        return "<h1>Erro na Interface do Chat</h1><p>Verifique os logs para detalhes</p>", 500

@app.route('/webhook', methods=['POST'])
def webhook():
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
            
            banco.salvar_mensagem(remetente, 'entrada', texto_mensagem, id_mensagem, 'recebido')
            
            logger.info("🧠 Processando mensagem com assistente médico...")
            texto_resposta = assistente.processar_mensagem(remetente, texto_mensagem)
            
            logger.info(f"🔍 Comprimento do texto de resposta: {len(texto_resposta)}")
            logger.info(f"🔍 Prévia do texto de resposta: {texto_resposta[:100]}...")
            
            COMPRIMENTO_MAXIMO = 1600
            if len(texto_resposta) > COMPRIMENTO_MAXIMO:
                logger.warning(f"⚠️ Resposta muito longa ({len(texto_resposta)} caracteres), truncando para {COMPRIMENTO_MAXIMO}")
                texto_resposta = texto_resposta[:COMPRIMENTO_MAXIMO-50] + "\n\n...(mensagem truncada)"
            
            banco.salvar_mensagem(remetente, 'saida', texto_resposta, status='enviado')
            
            logger.info(f"📤 Enviando resposta web para {remetente}")
            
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
        status_banco = banco.verificar_conexao() if hasattr(banco, 'verificar_conexao') else 'OK'
        
        return jsonify({
            'status': 'saudavel',
            'timestamp': datetime.now().isoformat(),
            'banco_dados': status_banco,
            'assistente_medico': 'OK'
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
        mensagens_recentes = banco.obter_mensagens_recentes(limite=10) if hasattr(banco, 'obter_mensagens_recentes') else []
        
        return jsonify({
            'status': 'informacoes_de_depuracao',
            'timestamp': datetime.now().isoformat(),
            'ambiente': os.getenv('AMBIENTE_FLASK', 'desenvolvimento'),
            'mensagens_recentes': mensagens_recentes,
            'endpoints': {
                '/': 'Interface web do chat',
                '/webhook': 'Processamento de mensagens (POST)',
                '/status': 'Atualizações de status (POST)',
                '/health': 'Verificação de saúde (GET)',
                '/debug': 'Informações de depuração (GET)'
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
    logger.info(f"🔗 Endpoint webhook: http://localhost:{porta}/webhook")
    
    app.run(host=host, port=porta, debug=debug)
