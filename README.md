# Chatbot WhatsApp dengan LLM dan Chat Orchestrator

Sistem chatbot WhatsApp yang menggunakan LLM (Large Language Model) dengan arsitektur microservices.

## Arsitektur

Proyek ini terdiri dari 2 service utama:

### 1. Chat Orchestrator
Service yang menangani logika chatbot dan integrasi dengan LLM.

**Fitur:**
- Integrasi dengan multiple LLM providers (OpenAI, Anthropic, Google Gemini)
- Session management dengan Redis
- Message history tracking
- RESTful API

**Endpoints:**
- `POST /chat` - Process chat message
- `DELETE /session/{session_id}` - Clear session history
- `GET /health` - Health check

### 2. WhatsApp Adapter
Service yang menangani integrasi dengan WhatsApp.

**Fitur:**
- Support multiple WhatsApp providers (Twilio, WhatsApp Business API)
- Webhook handling
- Message sending/receiving
- Integration dengan Chat Orchestrator

**Endpoints:**
- `POST /webhook` - Receive WhatsApp messages
- `GET /webhook` - Verify webhook
- `POST /send` - Send WhatsApp message
- `GET /health` - Health check

## Struktur Folder

```
chat-orchestrator/
├── config/
│   ├── __init__.py
│   └── settings.py
├── models/
│   ├── __init__.py
│   └── message.py
├── services/
│   ├── __init__.py
│   ├── llm_service.py
│   ├── chat_service.py
│   └── session_service.py
├── utils/
│   ├── __init__.py
│   └── logger.py
├── main.py
├── requirements.txt
├── .env.example
├── Dockerfile
└── start.sh

wa-adapter/
├── config/
│   ├── __init__.py
│   └── settings.py
├── models/
│   ├── __init__.py
│   └── message.py
├── services/
│   ├── __init__.py
│   ├── orchestrator_service.py
│   ├── whatsapp_provider.py
│   ├── twilio_provider.py
│   ├── waba_provider.py
│   └── provider_factory.py
├── handlers/
│   ├── __init__.py
│   └── message_handler.py
├── utils/
│   ├── __init__.py
│   └── logger.py
├── main.py
├── requirements.txt
├── .env.example
├── Dockerfile
└── start.sh
```

## Setup

### 1. Environment Variables

#### Chat Orchestrator
Copy `.env.example` ke `.env` di folder `chat-orchestrator/` dan isi nilai-nilai berikut:

```bash
# Server
HOST=0.0.0.0
PORT=8000

# LLM Provider (pilih: openai, anthropic, gemini)
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key_here

# Database (optional, untuk production)
REDIS_URL=redis://localhost:6379/0

# Security
API_KEY=your_api_key_here
```

#### WhatsApp Adapter
Copy `.env.example` ke `.env` di folder `wa-adapter/` dan isi nilai-nilai berikut:

```bash
# Server
HOST=0.0.0.0
PORT=8001

# WhatsApp Provider (pilih: twilio, waba)
WHATSAPP_PROVIDER=twilio

# Twilio (jika menggunakan Twilio)
TWILIO_ACCOUNT_SID=your_sid_here
TWILIO_AUTH_TOKEN=your_token_here
TWILIO_PHONE_NUMBER=+1234567890

# Chat Orchestrator
CHAT_ORCHESTRATOR_URL=http://localhost:8000
CHAT_ORCHESTRATOR_API_KEY=your_api_key_here

# Webhook
WEBHOOK_VERIFY_TOKEN=your_verify_token_here
```

### 2. Instalasi Dependencies

```bash
# Chat Orchestrator
cd chat-orchestrator
pip install -r requirements.txt

# WhatsApp Adapter
cd ../wa-adapter
pip install -r requirements.txt
```

### 3. Menjalankan Services

**Development:**
```bash
# Terminal 1 - Chat Orchestrator
cd chat-orchestrator
python main.py

# Terminal 2 - WhatsApp Adapter
cd wa-adapter
python main.py
```

**Menggunakan script:**
```bash
# Chat Orchestrator
cd chat-orchestrator
./start.sh

# WhatsApp Adapter
cd wa-adapter
./start.sh
```

## Deployment ke Render

### Opsi 1: Menggunakan render.yaml (Blueprint)

1. Push code ke GitHub repository
2. Login ke Render Dashboard
3. Klik "New" → "Blueprint"
4. Connect repository Anda
5. Render akan otomatis detect `render.yaml` dan deploy kedua services

### Opsi 2: Manual Deploy

1. Login ke Render Dashboard
2. Untuk setiap service (Chat Orchestrator & WA Adapter):
   - Klik "New" → "Web Service"
   - Connect repository
   - Pilih folder service (gunakan Root Directory: `chat-orchestrator` atau `wa-adapter`)
   - Set Build Command: `pip install -r requirements.txt`
   - Set Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Tambahkan Environment Variables sesuai `.env.example`

### Environment Variables di Render

**Chat Orchestrator:**
- `LLM_PROVIDER` - Provider LLM (openai/anthropic/gemini)
- `OPENAI_API_KEY` - API key dari OpenAI
- `REDIS_URL` - URL Redis (gunakan Render Redis addon)
- `API_KEY` - API key untuk autentikasi
- `WA_ADAPTER_URL` - URL wa-adapter service

**WhatsApp Adapter:**
- `WHATSAPP_PROVIDER` - Provider WhatsApp (twilio/waba)
- `TWILIO_ACCOUNT_SID` - Twilio Account SID
- `TWILIO_AUTH_TOKEN` - Twilio Auth Token
- `TWILIO_PHONE_NUMBER` - Nomor WhatsApp Twilio
- `CHAT_ORCHESTRATOR_URL` - URL chat-orchestrator service
- `CHAT_ORCHESTRATOR_API_KEY` - API key untuk chat orchestrator
- `WEBHOOK_VERIFY_TOKEN` - Token untuk verifikasi webhook

### Setup WhatsApp Webhook

Setelah deploy, set webhook URL di provider WhatsApp Anda:
- **Twilio**: `https://your-wa-adapter.onrender.com/webhook`
- **WABA**: `https://your-wa-adapter.onrender.com/webhook`

## Testing

### Test Chat Orchestrator
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "session_id": "test-session",
    "phone_number": "+1234567890",
    "message": "Halo!"
  }'
```

### Test WhatsApp Adapter
```bash
curl -X POST http://localhost:8001/send \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "to_number": "+1234567890",
    "message": "Test message"
  }'
```

## Troubleshooting

### Check logs
```bash
# Chat Orchestrator
cd chat-orchestrator
tail -f *.log

# WhatsApp Adapter
cd wa-adapter
tail -f *.log
```

### Common Issues

1. **LLM API Error**: Pastikan API key sudah benar dan memiliki credit
2. **Redis Connection Error**: Pastikan Redis sudah running atau REDIS_URL sudah benar
3. **WhatsApp Webhook Error**: Pastikan WEBHOOK_VERIFY_TOKEN sama dengan yang di provider
4. **Service Communication Error**: Pastikan URL antar service sudah benar

## Tech Stack

- **Framework**: FastAPI
- **LLM Providers**: OpenAI, Anthropic, Google Gemini
- **WhatsApp**: Twilio, WhatsApp Business API
- **Database**: Redis (session storage)
- **Deployment**: Render

## License

MIT
