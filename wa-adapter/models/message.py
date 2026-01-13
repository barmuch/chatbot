from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class WhatsAppMessage(BaseModel):
    from_number: str
    to_number: str
    message_id: str
    message_body: str
    timestamp: datetime = datetime.now()
    media_url: Optional[str] = None
    media_type: Optional[str] = None

class WebhookMessage(BaseModel):
    object: Optional[str] = None
    entry: Optional[list] = None

class SendMessageRequest(BaseModel):
    to_number: str
    message: str
    
class SendMessageResponse(BaseModel):
    message_id: str
    status: str
    timestamp: datetime = datetime.now()
