import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_from_directory
from medical_assistant import MedicalAssistant
from database import Database
import logging
import os
from datetime import datetime
from infobip_client import InfoBipClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log')
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Validate required InfoBip environment variables
REQUIRED_ENV_VARS = [
    'INFOBIP_API_KEY',
    'INFOBIP_BASE_URL',
    'INFOBIP_WHATSAPP_NUMBER'
]

missing_vars = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]
if missing_vars:
    error_msg = f"Missing required InfoBip environment variables: {', '.join(missing_vars)}"
    logger.error(error_msg)
    raise EnvironmentError(error_msg)

logger.info("🚀 Using InfoBip WhatsApp provider")

app = Flask(__name__)

# Initialize Database
try:
    db = Database()
    logger.info("Successfully initialized Database")
except Exception as e:
    logger.error(f"Failed to initialize Database: {str(e)}")
    raise

# Initialize Medical Assistant
try:
    medical_assistant = MedicalAssistant(db)
    logger.info("Successfully initialized Medical Assistant")
except Exception as e:
    logger.error(f"Failed to initialize Medical Assistant: {str(e)}")
    raise

# Initialize InfoBip WhatsApp client
try:
    whatsapp_client = InfoBipClient()
    logger.info("Successfully initialized InfoBip client")
except Exception as e:
    logger.error(f"Failed to initialize InfoBip client: {str(e)}")
    raise

def webhook_auth(f):
    """Decorator to handle InfoBip webhook authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Basic InfoBip webhook validation
        if not whatsapp_client.verify_webhook(request.get_json() or {}):
            logger.warning("⚠️ Invalid InfoBip webhook structure")
            return jsonify({'error': 'Invalid webhook'}), 400
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    """Health check endpoint"""
    stats = db.get_user_stats()
    return jsonify({
        'status': 'running',
        'service': 'Medical Chatbot API',
        'timestamp': datetime.utcnow().isoformat(),
        'statistics': stats
    })

@app.route('/test', methods=['GET'])
def test():
    """Test endpoint to verify API is working"""
    return jsonify({
        'status': 'success',
        'message': 'API está funcionando corretamente!',
        'timestamp': datetime.utcnow().isoformat(),
        'endpoints': {
            'webhook': '/webhook (POST) - Recebe mensagens do InfoBip',
            'webhook-debug': '/webhook-debug (POST) - Debug raw webhooks InfoBip',
            'status': '/status (POST) - Recebe atualizações de status',
            'test': '/test (GET) - Testa se a API está respondendo',
            'debug': '/debug (POST) - Testa processamento de mensagem',
            'history': '/history/<phone_number> (GET) - Histórico de conversas',
            'status-log': '/status-log (GET) - Log de status das mensagens'
        },
        'provider': 'InfoBip'
    })

@app.route('/webhook-debug', methods=['POST'])
def webhook_debug():
    """Debug endpoint to capture raw InfoBip webhooks"""
    try:
        # Capture raw webhook data
        raw_data = request.get_json()
        
        logger.info("🔍 DEBUG: Raw InfoBip webhook received")
        logger.info(f"🔍 DEBUG: Headers: {dict(request.headers)}")
        logger.info(f"🔍 DEBUG: Data: {raw_data}")
        
        # Try to parse with our client
        if raw_data:
            parsed = whatsapp_client.parse_incoming_webhook(raw_data)
            logger.info(f"🔍 DEBUG: Parsed result: {parsed}")
        
        return jsonify({
            'status': 'debug_received',
            'raw_data': raw_data,
            'parsed_data': parsed if raw_data else None,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Debug webhook error: {str(e)}", exc_info=True)
        return jsonify({
            'status': 'error',
            'error': str(e),
            'raw_data': request.get_json()
        }), 500

@app.route('/debug', methods=['POST', 'GET'])
def debug():
    """Debug endpoint to test message processing without InfoBip"""
    try:
        if request.method == 'GET':
            # Test with default message
            test_message = request.args.get('message', 'oi')
            test_phone = request.args.get('phone', '+5521999999999')
        else:
            # POST request
            test_message = request.json.get('message', 'oi') if request.is_json else request.form.get('message', 'oi')
            test_phone = request.json.get('phone', '+5521999999999') if request.is_json else request.form.get('phone', '+5521999999999')
        
        logger.info(f"🧪 DEBUG: Testing with message='{test_message}' phone='{test_phone}'")
        
        # Process message
        response_text = medical_assistant.process_message(test_phone, test_message)
        
        return jsonify({
            'status': 'success',
            'input': {
                'message': test_message,
                'phone': test_phone
            },
            'output': {
                'response': response_text,
                'length': len(response_text) if response_text else 0,
                'is_empty': not bool(response_text)
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Debug error: {str(e)}", exc_info=True)
        return jsonify({
            'status': 'error',
            'error': str(e),
            'traceback': str(e.__traceback__)
        }), 500

@app.route('/webhook', methods=['POST'])
@webhook_auth
def webhook():
    """Handle incoming InfoBip WhatsApp messages"""
    try:
        # Parse InfoBip webhook
        webhook_data = request.get_json()
        parsed_data = whatsapp_client.parse_incoming_webhook(webhook_data)
        
        if parsed_data.get('type') != 'message':
            logger.info(f"📊 Received non-message webhook: {parsed_data.get('type', 'unknown')}")
            return jsonify({'status': 'received'}), 200
        
        incoming_msg = parsed_data.get('body', '').strip()
        sender = parsed_data.get('from', '')
        message_sid = parsed_data.get('messageId', '')
        
        logger.info(f"📩 InfoBip message from {sender}: {incoming_msg[:100]}")
        logger.info(f"Message ID: {message_sid}")
        
        if not incoming_msg:
            return Response("No message body", status=400)
        
        # Save user and incoming message to database
        db.save_user(sender)
        db.save_message(sender, 'inbound', incoming_msg, message_sid, 'received')
        
        # Process the message with Medical Assistant
        response_text = medical_assistant.process_message(sender, incoming_msg)
        
        # CRITICAL DEBUG: Log response details
        logger.info(f"🔍 Response text length: {len(response_text) if response_text else 0}")
        logger.info(f"🔍 Response text preview: {response_text[:200] if response_text else 'EMPTY/NONE'}")
        
        if not response_text:
            logger.error("❌ Medical Assistant returned empty response!")
            response_text = "Desculpe, ocorreu um erro ao processar sua mensagem. Tente novamente."
        
        # WhatsApp has character limit
        MAX_LENGTH = 1600
        if len(response_text) > MAX_LENGTH:
            logger.warning(f"⚠️ Response too long ({len(response_text)} chars), truncating to {MAX_LENGTH}")
            response_text = response_text[:MAX_LENGTH-50] + "\n\n...(mensagem truncada)"
        
        # Save outgoing message to database
        db.save_message(sender, 'outbound', response_text, status='sent')
        
        # Send response via InfoBip API
        try:
            logger.info(f"📤 Sending InfoBip response to {sender}")
            response_id = whatsapp_client.send_message(sender, response_text)
            logger.info(f"✅ InfoBip response sent, ID: {response_id}")
            
            # Update message status in database
            db.save_message(sender, 'outbound', response_text, response_id, 'sent')
            
        except Exception as send_error:
            logger.error(f"❌ Error sending InfoBip response: {str(send_error)}", exc_info=True)
            # Still return 200 to acknowledge webhook, but log the error
        
        # InfoBip expects JSON response
        return jsonify({
            'status': 'received',
            'message': 'Message processed successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Error processing webhook: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/status', methods=['POST'])
@webhook_auth
def status_callback():
    """Handle InfoBip message status callbacks"""
    try:
        # Parse InfoBip status webhook
        webhook_data = request.get_json()
        parsed_data = whatsapp_client.parse_incoming_webhook(webhook_data)
        
        if parsed_data.get('type') != 'status':
            logger.info(f"📊 Received non-status webhook: {parsed_data.get('type', 'unknown')}")
            return jsonify({'status': 'received'}), 200
        
        message_sid = parsed_data.get('messageId', '')
        message_status = parsed_data.get('status', '')
        error_message = parsed_data.get('error', '')
        
        logger.info(f"📊 InfoBip status update for {message_sid}: {message_status}")
        if error_message:
            logger.error(f"❌ InfoBip Error: {error_message}")
        
        # Save status update to database
        db.save_message_status(message_sid, message_status, None, error_message)
        
        return jsonify({
            'status': 'received',
            'message_sid': message_sid,
            'message_status': message_status
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing status callback: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/history/<phone_number>', methods=['GET'])
def get_history(phone_number):
    """Get conversation history for a phone number"""
    try:
        # Ensure phone number has whatsapp: prefix
        if not phone_number.startswith('whatsapp:'):
            phone_number = f'whatsapp:{phone_number}'
        
        history = db.get_conversation_history(phone_number, limit=100)
        
        return jsonify({
            'phone_number': phone_number,
            'message_count': len(history),
            'messages': history
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting history: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/status-log', methods=['GET'])
def get_status_log():
    """Get all message status logs"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT message_sid, status, timestamp, error_code, error_message
            FROM message_status
            ORDER BY timestamp DESC
            LIMIT 50
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return jsonify({
            'status_count': len(rows),
            'status_logs': [
                {
                    'message_sid': row[0],
                    'status': row[1],
                    'timestamp': row[2],
                    'error_code': row[3],
                    'error_message': row[4]
                }
                for row in rows
            ]
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting status log: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

def send_whatsapp_message(to: str, body: str) -> str:
    """
    Send a WhatsApp message using InfoBip
    
    Args:
        to: Recipient's phone number (format: '5511999999999')
        body: Message content
        
    Returns:
        str: Message ID if successful
    """
    try:
        # Send via InfoBip
        message_id = whatsapp_client.send_message(to, body)
        logger.info(f"InfoBip message sent to {to}, ID: {message_id}")
        
        # Save to database
        db.save_message(to, 'outbound', body, message_id, 'sent')
        
        return message_id
        
    except Exception as e:
        logger.error(f"Error sending InfoBip WhatsApp message: {str(e)}")
        raise

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=os.getenv('FLASK_ENV') == 'development')
