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
            
            # InfoBip API payload
            payload = {
                "from": self.whatsapp_number,
                "to": to,
                "messageId": f"msg_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{to[-4:]}",
                "content": {
                    "text": body
                },
                "callbackData": os.getenv('BASE_URL', '') + "/webhook/status"
            }
            
            logger.info(f"📤 Sending InfoBip message to {to}")
            logger.debug(f"Payload: {payload}")
            
            response = self.session.post(
                f"{self.base_url}/message",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                message_id = result.get('messageId')
                logger.info(f"✅ InfoBip message sent successfully, ID: {message_id}")
                return message_id
            else:
                logger.error(f"❌ InfoBip API error: {response.status_code} - {response.text}")
                raise Exception(f"InfoBip API error: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Error sending InfoBip message: {str(e)}")
            raise
    
    def parse_incoming_webhook(self, request_data: Dict) -> Dict:
        """
        Parse incoming webhook from InfoBip
        
        Args:
            request_data: Raw webhook data from InfoBip
            
        Returns:
            Dict with parsed message data
        """
        try:
            # InfoBip webhook structure
            if 'results' in request_data and len(request_data['results']) > 0:
                result = request_data['results'][0]
                
                # Message received webhook
                if 'message' in result:
                    message = result['message']
                    return {
                        'from': message.get('from', ''),
                        'body': message.get('content', {}).get('text', ''),
                        'messageId': message.get('messageId', ''),
                        'type': 'message'
                    }
                
                # Status update webhook
                elif 'status' in result:
                    return {
                        'messageId': result.get('messageId', ''),
                        'status': result.get('status', {}).get('groupName', ''),
                        'error': result.get('error', {}).get('description', ''),
                        'type': 'status'
                    }
            
            logger.warning("⚠️ Unknown webhook structure from InfoBip")
            return {}
            
        except Exception as e:
            logger.error(f"❌ Error parsing InfoBip webhook: {str(e)}")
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
