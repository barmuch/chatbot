from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from models.message import ChatRequest, ChatResponse
from services.chat_service import ChatService
from services.session_service import SessionService
from config.settings import settings
from utils.logger import setup_logger
from typing import Optional
import uvicorn

app = FastAPI(title="Chat Orchestrator", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logger
logger = setup_logger(__name__)

# Services
chat_service = ChatService()
session_service = SessionService()

# Security dependency
async def verify_api_key(x_api_key: Optional[str] = Header(None)):
    if settings.API_KEY and x_api_key != settings.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

@app.on_event("startup")
async def startup():
    logger.info("Starting Chat Orchestrator...")
    await session_service.connect()
    logger.info(f"Connected to Redis: {settings.REDIS_URL is not None}")

@app.on_event("shutdown")
async def shutdown():
    logger.info("Shutting down Chat Orchestrator...")
    await session_service.disconnect()

@app.get("/")
async def root():
    return {
        "service": "Chat Orchestrator",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    api_key: str = Depends(verify_api_key)
):
    """Process chat message and return LLM response"""
    try:
        logger.info(f"Processing message for session: {request.session_id}")
        response = await chat_service.process_message(request)
        return response
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/session/{session_id}")
async def clear_session(
    session_id: str,
    api_key: str = Depends(verify_api_key)
):
    """Clear conversation history for a session"""
    try:
        await session_service.clear_session(session_id)
        return {"message": f"Session {session_id} cleared"}
    except Exception as e:
        logger.error(f"Clear session error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
