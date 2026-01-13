import httpx
from config.settings import settings
from models.message import WhatsAppMessage
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ChatOrchestratorService:
    def __init__(self):
        self.base_url = settings.CHAT_ORCHESTRATOR_URL
        self.api_key = settings.CHAT_ORCHESTRATOR_API_KEY
    
    async def send_to_orchestrator(self, message: WhatsAppMessage) -> str:
        """Send message to chat orchestrator and get response"""
        try:
            async with httpx.AsyncClient() as client:
                headers = {}
                if self.api_key:
                    headers["X-API-Key"] = self.api_key
                
                response = await client.post(
                    f"{self.base_url}/chat",
                    json={
                        "session_id": message.from_number,
                        "phone_number": message.from_number,
                        "message": message.message_body,
                        "metadata": {
                            "message_id": message.message_id,
                            "timestamp": message.timestamp.isoformat()
                        }
                    },
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                return data.get("response", "Maaf, terjadi kesalahan.")
        
        except httpx.HTTPError as e:
            logger.error(f"Error communicating with orchestrator: {str(e)}")
            return "Maaf, layanan sedang tidak tersedia. Silakan coba lagi nanti."
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return "Maaf, terjadi kesalahan."
