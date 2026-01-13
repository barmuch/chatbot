import httpx
from services.whatsapp_provider import WhatsAppProvider
from models.message import WhatsAppMessage, SendMessageRequest, SendMessageResponse
from config.settings import settings
from utils.logger import setup_logger
from typing import Optional
from datetime import datetime

logger = setup_logger(__name__)

class WABAProvider(WhatsAppProvider):
    """WhatsApp Business API Provider"""
    
    def __init__(self):
        self.phone_number_id = settings.WABA_PHONE_NUMBER_ID
        self.access_token = settings.WABA_ACCESS_TOKEN
        self.base_url = f"https://graph.facebook.com/v18.0/{self.phone_number_id}"
    
    async def send_message(self, request: SendMessageRequest) -> SendMessageResponse:
        """Send message via WhatsApp Business API"""
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "messaging_product": "whatsapp",
                    "to": request.to_number,
                    "type": "text",
                    "text": {
                        "body": request.message
                    }
                }
                
                response = await client.post(
                    f"{self.base_url}/messages",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                return SendMessageResponse(
                    message_id=data.get("messages", [{}])[0].get("id", ""),
                    status="sent"
                )
        except Exception as e:
            logger.error(f"WABA send error: {str(e)}")
            raise
    
    async def handle_incoming_message(self, payload: dict) -> Optional[WhatsAppMessage]:
        """Handle incoming WhatsApp Business API webhook"""
        try:
            entry = payload.get("entry", [{}])[0]
            changes = entry.get("changes", [{}])[0]
            value = changes.get("value", {})
            messages = value.get("messages", [])
            
            if not messages:
                return None
            
            message = messages[0]
            from_number = message.get("from")
            message_id = message.get("id")
            message_type = message.get("type")
            
            if message_type != "text":
                return None
            
            message_body = message.get("text", {}).get("body", "")
            
            if not message_body:
                return None
            
            return WhatsAppMessage(
                from_number=from_number,
                to_number=self.phone_number_id,
                message_id=message_id,
                message_body=message_body
            )
        except Exception as e:
            logger.error(f"WABA parse error: {str(e)}")
            return None
