from abc import ABC, abstractmethod
from models.message import WhatsAppMessage, SendMessageRequest, SendMessageResponse
from typing import Optional

class WhatsAppProvider(ABC):
    @abstractmethod
    async def send_message(self, request: SendMessageRequest) -> SendMessageResponse:
        """Send a message via WhatsApp"""
        pass
    
    @abstractmethod
    async def handle_incoming_message(self, payload: dict) -> Optional[WhatsAppMessage]:
        """Handle incoming webhook message"""
        pass
