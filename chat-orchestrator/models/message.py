from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class Message(BaseModel):
    id: Optional[str] = None
    session_id: str
    sender: str  # user or bot
    content: str
    timestamp: datetime = datetime.now()
    metadata: Optional[dict] = None

class ChatRequest(BaseModel):
    session_id: str
    phone_number: str
    message: str
    metadata: Optional[dict] = None

class ChatResponse(BaseModel):
    session_id: str
    response: str
    timestamp: datetime = datetime.now()
    metadata: Optional[dict] = None
