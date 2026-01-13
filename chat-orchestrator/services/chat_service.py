from typing import List, Dict
from models.message import Message, ChatRequest, ChatResponse
from services.llm_service import LLMService
from services.session_service import SessionService
from datetime import datetime

class ChatService:
    def __init__(self):
        self.llm_service = LLMService()
        self.session_service = SessionService()
    
    async def process_message(self, request: ChatRequest) -> ChatResponse:
        """Process incoming message and generate response"""
        try:
            # Save user message
            user_message = Message(
                session_id=request.session_id,
                sender="user",
                content=request.message,
                metadata=request.metadata
            )
            await self.session_service.save_message(user_message)
            
            # Get conversation history
            history = await self.session_service.get_history(request.session_id)
            
            # Format messages for LLM
            messages = self._format_messages(history)
            
            # Generate response
            response_text = await self.llm_service.generate_response(messages)
            
            # Save bot response
            bot_message = Message(
                session_id=request.session_id,
                sender="bot",
                content=response_text
            )
            await self.session_service.save_message(bot_message)
            
            return ChatResponse(
                session_id=request.session_id,
                response=response_text
            )
        
        except Exception as e:
            raise Exception(f"Chat processing error: {str(e)}")
    
    def _format_messages(self, history: List[Message]) -> List[Dict[str, str]]:
        """Format message history for LLM"""
        messages = [
            {
                "role": "system",
                "content": "Anda adalah asisten chatbot WhatsApp yang membantu pengguna dengan ramah dan profesional."
            }
        ]
        
        for msg in history:
            messages.append({
                "role": "user" if msg.sender == "user" else "assistant",
                "content": msg.content
            })
        
        return messages
