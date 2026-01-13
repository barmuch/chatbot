#!/bin/bash
# Start Chat Orchestrator

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Install dependencies
pip install -r requirements.txt

echo "Starting Chat Orchestrator..."
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
