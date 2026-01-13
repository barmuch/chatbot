from services.whatsapp_provider import WhatsAppProvider
from services.twilio_provider import TwilioProvider
from services.waba_provider import WABAProvider
from config.settings import settings

def get_whatsapp_provider() -> WhatsAppProvider:
    """Factory function to get WhatsApp provider based on configuration"""
    provider = settings.WHATSAPP_PROVIDER.lower()
    
    if provider == "twilio":
        return TwilioProvider()
    elif provider == "waba":
        return WABAProvider()
    else:
        # Default to Twilio
        return TwilioProvider()
