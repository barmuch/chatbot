from fastapi import FastAPI, Request, HTTPException, Depends, Header
from fastapi.responses import PlainTextResponse
from models.message import WebhookMessage, SendMessageRequest
from handlers.message_handler import MessageHandler
from services.provider_factory import get_whatsapp_provider
from config.settings import settings
from utils.logger import setup_logger
from typing import Optional
import uvicorn

app = FastAPI(title="WhatsApp Adapter", version="1.0.0")

# Logger
logger = setup_logger(__name__)

# Handlers
message_handler = MessageHandler()
whatsapp_provider = get_whatsapp_provider()

# Security dependency
async def verify_api_key(x_api_key: Optional[str] = Header(None)):
    if settings.API_KEY and x_api_key != settings.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

@app.get("/")
async def root():
    return {
        "service": "WhatsApp Adapter",
        "version": "1.0.0",
        "status": "running",
        "provider": settings.WHATSAPP_PROVIDER
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/webhook")
async def verify_webhook(request: Request):
    """Verify webhook for WhatsApp Business API"""
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")
    
    if mode == "subscribe" and token == settings.WEBHOOK_VERIFY_TOKEN:
        logger.info("Webhook verified successfully")
        return PlainTextResponse(challenge)
    else:
        logger.warning("Webhook verification failed")
        raise HTTPException(status_code=403, detail="Verification failed")

@app.post("/webhook")
async def handle_webhook(request: Request):
    """Handle incoming WhatsApp messages"""
    try:
        payload = await request.json()
        logger.info(f"Received webhook: {payload}")
        
        # Parse incoming message based on provider
        message = await whatsapp_provider.handle_incoming_message(payload)
        
        if message:
            # Handle message asynchronously
            await message_handler.handle_incoming_message(message)
        
        return {"status": "ok"}
    
    except Exception as e:
        logger.error(f"Webhook error: {str(e)}")
        # Return 200 to prevent webhook retries
        return {"status": "error", "message": str(e)}

@app.post("/send")
async def send_message(
    request: SendMessageRequest,
    api_key: str = Depends(verify_api_key)
):
    """Send message via WhatsApp"""
    try:
        response = await whatsapp_provider.send_message(request)
        return response
    except Exception as e:
        logger.error(f"Send message error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
