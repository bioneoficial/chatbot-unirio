import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify, Response
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
from dotenv import load_dotenv
from functools import wraps
from database import Database
from medical_assistant import MedicalAssistant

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

# Validate required environment variables
REQUIRED_ENV_VARS = [
    'TWILIO_ACCOUNT_SID',
    'TWILIO_AUTH_TOKEN',
    'TWILIO_WHATSAPP_NUMBER'
]

missing_vars = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]
if missing_vars:
    error_msg = f"Missing required environment variables: {', '.join(missing_vars)}"
    logger.error(error_msg)
    raise EnvironmentError(error_msg)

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

# Initialize Twilio client
try:
    twilio_client = Client(os.getenv('TWILIO_ACCOUNT_SID'), os.getenv('TWILIO_AUTH_TOKEN'))
    logger.info("Successfully initialized Twilio client")
except Exception as e:
    logger.error(f"Failed to initialize Twilio client: {str(e)}")
    raise

def twilio_webhook(f):
    """Decorator to handle Twilio webhook requests"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Verify the request is from Twilio (basic validation)
        # In production, you should verify the request signature
        # https://www.twilio.com/docs/usage/webhooks/webhooks-security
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
            'webhook': '/webhook (POST) - Recebe mensagens do Twilio',
            'status': '/status (POST) - Recebe atualizações de status do Twilio',
            'test': '/test (GET) - Testa se a API está respondendo',
            'debug': '/debug (POST) - Testa processamento de mensagem',
            'history': '/history/<phone_number> (GET) - Histórico de conversas',
            'status-log': '/status-log (GET) - Log de status das mensagens'
        }
    })

@app.route('/debug', methods=['POST', 'GET'])
def debug():
    """Debug endpoint to test message processing without Twilio"""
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
@twilio_webhook
def webhook():
    """Handle incoming WhatsApp messages"""
    try:
        incoming_msg = request.values.get('Body', '').strip()
        sender = request.values.get('From', '')
        message_sid = request.values.get('MessageSid', '')
        
        logger.info(f"📩 Received message from {sender}: {incoming_msg[:100]}")
        logger.info(f"Message SID: {message_sid}")
        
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
        
        # WhatsApp/Twilio has 1600 character limit
        MAX_LENGTH = 1600
        if len(response_text) > MAX_LENGTH:
            logger.warning(f"⚠️ Response too long ({len(response_text)} chars), truncating to {MAX_LENGTH}")
            response_text = response_text[:MAX_LENGTH-50] + "\n\n...(mensagem truncada)"
        
        # Save outgoing message to database
        db.save_message(sender, 'outbound', response_text, status='sent')
        
        # Create TwiML response
        try:
            resp = MessagingResponse()
            resp.message(response_text)
            twiml_str = str(resp)
            
            logger.info(f"🔍 TwiML length: {len(twiml_str)} chars")
            logger.info(f"🔍 TwiML response (first 300): {twiml_str[:300]}")
            logger.info(f"✅ Response sent to {sender}")
            
            return twiml_str, 200, {'Content-Type': 'text/xml'}
            
        except Exception as twiml_error:
            logger.error(f"❌ Error creating TwiML: {str(twiml_error)}", exc_info=True)
            # Fallback to simple response
            simple_resp = MessagingResponse()
            simple_resp.message("Erro ao processar resposta. Tente novamente.")
            return str(simple_resp), 200, {'Content-Type': 'text/xml'}
        
    except Exception as e:
        logger.error(f"❌ Error processing webhook: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/status', methods=['POST'])
@twilio_webhook
def status_callback():
    """Handle Twilio message status callbacks"""
    try:
        message_sid = request.values.get('MessageSid', '')
        message_status = request.values.get('MessageStatus', '')
        error_code = request.values.get('ErrorCode', None)
        error_message = request.values.get('ErrorMessage', None)
        to = request.values.get('To', '')
        
        logger.info(f"📊 Status update for {message_sid}: {message_status}")
        if error_code:
            logger.error(f"❌ Error {error_code}: {error_message}")
        
        # Save status update to database
        db.save_message_status(message_sid, message_status, error_code, error_message)
        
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
    Send a WhatsApp message using Twilio
    
    Args:
        to: Recipient's phone number (format: '5511999999999')
        body: Message content
        
    Returns:
        str: Message SID if successful
    """
    try:
        message = twilio_client.messages.create(
            from_=f"whatsapp:{os.getenv('TWILIO_WHATSAPP_NUMBER')}",
            body=body,
            to=f'whatsapp:{to}',
            status_callback=f"{os.getenv('BASE_URL', '')}/status"
        )
        logger.info(f"Message sent to {to}, SID: {message.sid}")
        
        # Save to database
        db.save_message(to, 'outbound', body, message.sid, 'sent')
        
        return message.sid
    except Exception as e:
        logger.error(f"Error sending WhatsApp message: {str(e)}")
        raise

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=os.getenv('FLASK_ENV') == 'development')
