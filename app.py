import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify, Response
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
from dotenv import load_dotenv
from functools import wraps
from database import Database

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
            'history': '/history/<phone_number> (GET) - Histórico de conversas'
        }
    })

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
        
        # Process the message (simple response for now)
        response_text = process_message(incoming_msg.lower(), sender)
        
        # Save outgoing message to database
        db.save_message(sender, 'outbound', response_text, status='sent')
        
        # Create TwiML response
        resp = MessagingResponse()
        resp.message(response_text)
        
        logger.info(f"✅ Response sent to {sender}")
        return str(resp), 200, {'Content-Type': 'text/xml'}
        
    except Exception as e:
        logger.error(f"❌ Error processing webhook: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

def process_message(message: str, sender: str) -> str:
    """Process incoming message and return response"""
    # Simple response logic - this will be replaced with your medical rules system
    if not message:
        return "Por favor, envie uma mensagem válida."
    
    if any(greeting in message for greeting in ['oi', 'olá', 'ola', 'eae', 'e aí', 'e ai']):
        return (
            "Olá! Eu sou seu assistente médico virtual. "
            "Como posso te ajudar hoje?\n\n"
            "Você pode me perguntar sobre:\n"
            "• Sintomas\n"
            "• Medicamentos\n"
            "• Primeiros socorros\n"
            "• E mais..."
        )
    elif 'ajuda' in message or 'help' in message:
        return (
            "Estou aqui para ajudar! Você pode me perguntar sobre:\n\n"
            "• Informações sobre medicamentos\n"
            "• Verificação de sintomas\n"
            "• Primeiros socorros\n"
            "• Dicas de saúde\n\n"
            "Sobre o que você gostaria de saber?"
        )
    else:
        return (
            "Obrigado pela sua mensagem! No momento, estou em fase de desenvolvimento. "
            "Em breve, poderei ajudar com informações médicas.\n\n"
            "Por enquanto, posso te ajudar com informações sobre sintomas, medicamentos ou primeiros socorros. "
            "O que você gostaria de saber?"
        )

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
