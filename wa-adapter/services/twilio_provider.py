import httpx
from services.whatsapp_provider import WhatsAppProvider
from models.message import WhatsAppMessage, SendMessageRequest, SendMessageResponse
from config.settings import settings
from utils.logger import setup_logger
from typing import Optional
from datetime import datetime

logger = setup_logger(__name__)

class TwilioProvider(WhatsAppProvider):
    def __init__(self):
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.phone_number = settings.TWILIO_PHONE_NUMBER
        self.base_url = f"https://api.twilio.com/2010-04-01/Accounts/{self.account_sid}"
    
    async def send_message(self, request: SendMessageRequest) -> SendMessageResponse:
        """Send message via Twilio"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/Messages.json",
                    auth=(self.account_sid, self.auth_token),
                    data={
                        "From": f"whatsapp:{self.phone_number}",
                        "To": f"whatsapp:{request.to_number}",
                        "Body": request.message
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                return SendMessageResponse(
                    message_id=data.get("sid"),
                    status="sent"
                )
        except Exception as e:
            logger.error(f"Twilio send error: {str(e)}")
            raise
    
    async def handle_incoming_message(self, payload: dict) -> Optional[WhatsAppMessage]:
        """Handle incoming Twilio webhook"""
        try:
            from_number = payload.get("From", "").replace("whatsapp:", "")
            to_number = payload.get("To", "").replace("whatsapp:", "")
            message_body = payload.get("Body", "")
            message_id = payload.get("MessageSid", "")
            
            if not message_body:
                return None
            
            return WhatsAppMessage(
                from_number=from_number,
                to_number=to_number,
                message_id=message_id,
                message_body=message_body
            )
        except Exception as e:
            logger.error(f"Twilio parse error: {str(e)}")
            return None
