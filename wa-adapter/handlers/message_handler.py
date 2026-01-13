from models.message import WhatsAppMessage, SendMessageRequest
from services.orchestrator_service import ChatOrchestratorService
from services.provider_factory import get_whatsapp_provider
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MessageHandler:
    def __init__(self):
        self.orchestrator = ChatOrchestratorService()
        self.whatsapp_provider = get_whatsapp_provider()
    
    async def handle_incoming_message(self, message: WhatsAppMessage):
        """Handle incoming WhatsApp message"""
        try:
            logger.info(f"Processing message from {message.from_number}")
            
            # Send to chat orchestrator
            response_text = await self.orchestrator.send_to_orchestrator(message)
            
            # Send response back via WhatsApp
            send_request = SendMessageRequest(
                to_number=message.from_number,
                message=response_text
            )
            
            await self.whatsapp_provider.send_message(send_request)
            
            logger.info(f"Response sent to {message.from_number}")
        
        except Exception as e:
            logger.error(f"Error handling message: {str(e)}")
            # Send error message
            try:
                error_request = SendMessageRequest(
                    to_number=message.from_number,
                    message="Maaf, terjadi kesalahan. Silakan coba lagi."
                )
                await self.whatsapp_provider.send_message(error_request)
            except:
                pass
