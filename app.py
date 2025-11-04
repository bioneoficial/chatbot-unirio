import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_from_directory
from medical_assistant import MedicalAssistant
from database import Database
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
    db = Database()
    logger.info("Successfully initialized Database")
except Exception as e:
    logger.error(f"Failed to initialize Database: {str(e)}")
    raise

try:
    medical_assistant = MedicalAssistant(database=db)
    logger.info("Successfully initialized Medical Assistant")
except Exception as e:
    logger.error(f"Failed to initialize Medical Assistant: {str(e)}")
    raise

@app.route('/')
def index():
    try:
        return send_from_directory('.', 'web_chat.html')
    except Exception as e:
        logger.error(f"Error serving web_chat.html: {str(e)}")
        return "<h1>Chat Interface Error</h1><p>Check logs for details</p>", 500

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        logger.info("📩 Received web chat message")
        
        request_data = request.get_json()
        logger.info(f"🔍 Raw webhook data: {request_data}")
        
        if not request_data:
            logger.error("❌ No data received in webhook")
            return jsonify({'error': 'No data received'}), 400
        
        if 'results' in request_data and len(request_data['results']) > 0:
            result = request_data['results'][0]
            
            sender = result.get('from', 'web_user')
            message_text = result.get('message', {}).get('text', '')
            message_id = result.get('messageId', f'web_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
            
            logger.info(f"📩 Web message from {sender}: {message_text}")
            logger.info(f"📝 Message ID: {message_id}")
            
            if not message_text:
                logger.warning("⚠️ No message text found")
                return jsonify({'error': 'No message text'}), 400
            
            db.save_message(sender, 'inbound', message_text, message_id, 'received')
            
            logger.info("🧠 Processing message with medical assistant...")
            response_text = medical_assistant.process_message(sender, message_text)
            
            logger.info(f"🔍 Response text length: {len(response_text)}")
            logger.info(f"🔍 Response text preview: {response_text[:100]}...")
            
            MAX_LENGTH = 1600
            if len(response_text) > MAX_LENGTH:
                logger.warning(f"⚠️ Response too long ({len(response_text)} chars), truncating to {MAX_LENGTH}")
                response_text = response_text[:MAX_LENGTH-50] + "\n\n...(mensagem truncada)"
            
            db.save_message(sender, 'outbound', response_text, status='sent')
            
            logger.info(f"📤 Sending web response to {sender}")
            
            return jsonify({
                'status': 'received',
                'message': response_text,
                'messageId': f'web_response_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'timestamp': datetime.now().isoformat()
            }), 200
            
        else:
            logger.error(f"❌ Invalid webhook format: {list(request_data.keys())}")
            return jsonify({'error': 'Invalid webhook format'}), 400
            
    except Exception as e:
        logger.error(f"❌ Error processing webhook: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/status', methods=['POST'])
def status():
    try:
        logger.info("📊 Received status update")
        request_data = request.get_json()
        logger.info(f"🔍 Status data: {request_data}")
        
        return jsonify({'status': 'received'}), 200
        
    except Exception as e:
        logger.error(f"❌ Error processing status: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/health', methods=['GET'])
def health():
    try:
        db_status = db.check_connection() if hasattr(db, 'check_connection') else 'OK'
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'database': db_status,
            'medical_assistant': 'OK'
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/debug', methods=['GET'])
def debug():
    try:
        recent_messages = db.get_recent_messages(limit=10) if hasattr(db, 'get_recent_messages') else []
        
        return jsonify({
            'status': 'debug info',
            'timestamp': datetime.now().isoformat(),
            'environment': os.getenv('AMBIENTE_FLASK', 'development'),
            'recent_messages': recent_messages,
            'endpoints': {
                '/': 'Web chat interface',
                '/webhook': 'Message processing (POST)',
                '/status': 'Status updates (POST)',
                '/health': 'Health check (GET)',
                '/debug': 'Debug info (GET)'
            }
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Debug endpoint failed: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORTA', 5000))
    host = os.getenv('HOST', '0.0.0.0')
    debug = os.getenv('AMBIENTE_FLASK', 'development') == 'development'
    
    logger.info(f"🚀 Starting Web Chat Bot on {host}:{port}")
    logger.info(f"📱 Web interface: http://localhost:{port}")
    logger.info(f"🔗 Webhook endpoint: http://localhost:{port}/webhook")
    
    app.run(host=host, port=port, debug=debug)
