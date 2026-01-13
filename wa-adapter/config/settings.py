import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Server Configuration
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8001))
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # WhatsApp Configuration
    WHATSAPP_PROVIDER = os.getenv("WHATSAPP_PROVIDER", "whatsapp-web.js")  # whatsapp-web.js, twilio, waba
    
    # Twilio Configuration (if using Twilio)
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")
    
    # WhatsApp Business API (if using WABA)
    WABA_PHONE_NUMBER_ID = os.getenv("WABA_PHONE_NUMBER_ID")
    WABA_ACCESS_TOKEN = os.getenv("WABA_ACCESS_TOKEN")
    WABA_VERIFY_TOKEN = os.getenv("WABA_VERIFY_TOKEN")
    
    # Chat Orchestrator Configuration
    CHAT_ORCHESTRATOR_URL = os.getenv("CHAT_ORCHESTRATOR_URL", "http://localhost:8000")
    CHAT_ORCHESTRATOR_API_KEY = os.getenv("CHAT_ORCHESTRATOR_API_KEY")
    
    # Webhook Configuration
    WEBHOOK_VERIFY_TOKEN = os.getenv("WEBHOOK_VERIFY_TOKEN")
    
    # Session Configuration
    SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT", 3600))  # 1 hour
    
    # Security
    API_KEY = os.getenv("API_KEY")
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()
