"""
InfoBip WhatsApp Client
Replacement for Twilio integration
"""

import os
import requests
import logging
from typing import Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class InfoBipClient:
    """InfoBip WhatsApp API Client"""
    
    def __init__(self):
        self.api_key = os.getenv('INFOBIP_API_KEY')
        self.base_url = os.getenv('INFOBIP_BASE_URL', '8kp6x1.api.infobip.com')
        self.whatsapp_number = os.getenv('INFOBIP_WHATSAPP_NUMBER')
        
        if not all([self.api_key, self.base_url, self.whatsapp_number]):
            raise ValueError("Missing required InfoBip environment variables")
        
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'App {self.api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        self.base_url = f"https://{self.base_url}/whatsapp/1"
        logger.info(f"InfoBip client initialized with base URL: {self.base_url}")
    
    def send_message(self, to: str, body: str) -> str:
        """
        Send WhatsApp message via InfoBip
        
        Args:
            to: Recipient phone number (format: '5511999999999')
            body: Message content
            
        Returns:
            str: Message ID if successful
        """
        try:
            # Clean phone number - remove whatsapp: prefix if present
            if to.startswith('whatsapp:'):
                to = to.replace('whatsapp:', '')
            
            # InfoBip API payload (formato WhatsApp text message)
            payload = {
                "from": self.whatsapp_number,
                "to": to,
                "content": {
                    "text": body
                },
                "callbackData": os.getenv('BASE_URL', '') + "/status"
            }
            
            logger.info(f"📤 Sending InfoBip message to {to}")
            logger.debug(f"Payload: {payload}")
            
            response = self.session.post(
                f"https://{os.getenv('INFOBIP_BASE_URL')}/whatsapp/1/message/text",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"🔍 InfoBip API response: {result}")
                
                # Try different possible messageId locations (WhatsApp format)
                message_id = (
                    result.get('messageId') or 
                    result.get('messages', [{}])[0].get('messageId') if result.get('messages') else
                    result.get('results', [{}])[0].get('messageId') if result.get('results') else
                    None
                )
                
                # Debug: Show all possible keys
                logger.info(f"🔍 Available keys in response: {list(result.keys())}")
                if 'messageId' in result:
                    logger.info(f"🔍 Found messageId directly: {result['messageId']}")
                
                if message_id:
                    logger.info(f"✅ InfoBip message sent successfully, ID: {message_id}")
                    return message_id
                else:
                    logger.warning(f"⚠️ InfoBip response missing messageId: {result}")
                    return f"manual_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            else:
                logger.error(f"❌ InfoBip API error: {response.status_code} - {response.text}")
                raise Exception(f"InfoBip API error: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Error sending InfoBip message: {str(e)}")
            raise
    
    def parse_incoming_webhook(self, request_data: Dict) -> Dict:
        """
        Parse incoming webhook from InfoBip (MO_OTT_CONTACT format)
        
        Args:
            request_data: Raw webhook data from InfoBip
            
        Returns:
            Dict with parsed message data
        """
        try:
            # Log raw webhook for debugging
            logger.info(f"🔍 Raw InfoBip webhook: {request_data}")
            
            # InfoBip MO_OTT_CONTACT webhook structure
            if 'results' in request_data and len(request_data['results']) > 0:
                result = request_data['results'][0]
                
                # Message received webhook (MO_OTT_CONTACT format)
                if 'message' in result and 'from' in result and 'to' in result:
                    message = result['message']
                    
                    # Extract message content based on type
                    message_text = ''
                    if message.get('type') == 'TEXT':
                        message_text = message.get('text', '')
                    elif 'content' in message:
                        message_text = message.get('content', {}).get('text', '')
                    elif 'text' in message:
                        message_text = message.get('text', '')
                    
                    parsed_data = {
                        'from': result.get('from', ''),
                        'body': message_text,
                        'messageId': result.get('messageId', ''),
                        'type': 'message',
                        'receivedAt': result.get('receivedAt', ''),
                        'to': result.get('to', '')
                    }
                    
                    logger.info(f"✅ Parsed InfoBip message: {parsed_data}")
                    return parsed_data
                
                # Status update webhook
                elif 'status' in result:
                    parsed_data = {
                        'messageId': result.get('messageId', ''),
                        'status': result.get('status', {}).get('groupName', ''),
                        'error': result.get('error', {}).get('description', ''),
                        'type': 'status'
                    }
                    
                    logger.info(f"✅ Parsed InfoBip status: {parsed_data}")
                    return parsed_data
            
            # Try alternative structure (direct message)
            elif 'messageId' in request_data and 'from' in request_data:
                message_text = ''
                if 'message' in request_data:
                    message = request_data['message']
                    if message.get('type') == 'TEXT':
                        message_text = message.get('text', '')
                    elif 'content' in message:
                        message_text = message.get('content', {}).get('text', '')
                    elif 'text' in message:
                        message_text = message.get('text', '')
                
                parsed_data = {
                    'from': request_data.get('from', ''),
                    'body': message_text,
                    'messageId': request_data.get('messageId', ''),
                    'type': 'message',
                    'receivedAt': request_data.get('receivedAt', ''),
                    'to': request_data.get('to', '')
                }
                
                logger.info(f"✅ Parsed InfoBip message (direct): {parsed_data}")
                return parsed_data
            
            logger.warning(f"⚠️ Unknown webhook structure from InfoBip: {list(request_data.keys())}")
            return {}
            
        except Exception as e:
            logger.error(f"❌ Error parsing InfoBip webhook: {str(e)}")
            logger.error(f"❌ Webhook data: {request_data}")
            return {}
    
    def verify_webhook(self, request_data: Dict) -> bool:
        """
        Basic webhook verification
        In production, implement proper signature verification
        
        Args:
            request_data: Raw webhook data
            
        Returns:
            bool: True if webhook appears valid
        """
        try:
            # Basic validation - check if it has expected InfoBip structure
            return 'results' in request_data or 'messageId' in request_data
        except:
            return False
