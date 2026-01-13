from typing import List, Optional
from models.message import Message
from config.settings import settings
import redis.asyncio as redis
import json
from datetime import datetime, timedelta

class SessionService:
    def __init__(self):
        self.redis_client = None
        self.max_history = settings.MAX_HISTORY_LENGTH
    
    async def connect(self):
        """Connect to Redis"""
        if settings.REDIS_URL:
            self.redis_client = await redis.from_url(settings.REDIS_URL)
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis_client:
            await self.redis_client.close()
    
    async def save_message(self, message: Message):
        """Save message to session history"""
        if not self.redis_client:
            return
        
        key = f"session:{message.session_id}"
        message_data = message.model_dump_json()
        
        # Add to list
        await self.redis_client.lpush(key, message_data)
        
        # Trim to max history
        await self.redis_client.ltrim(key, 0, self.max_history - 1)
        
        # Set expiry (24 hours)
        await self.redis_client.expire(key, 86400)
    
    async def get_history(self, session_id: str, limit: Optional[int] = None) -> List[Message]:
        """Get conversation history for a session"""
        if not self.redis_client:
            return []
        
        key = f"session:{session_id}"
        limit = limit or self.max_history
        
        messages_data = await self.redis_client.lrange(key, 0, limit - 1)
        messages = [Message(**json.loads(msg)) for msg in reversed(messages_data)]
        
        return messages
    
    async def clear_session(self, session_id: str):
        """Clear session history"""
        if not self.redis_client:
            return
        
        key = f"session:{session_id}"
        await self.redis_client.delete(key)
