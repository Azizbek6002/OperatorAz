#!/bin/bash
set -e
cd "$(dirname "$0")/../backend"

if [ ! -d ".venv" ]; then
  echo "Virtualenv yaratilmoqda..."
  python3 -m venv .venv
fi

source .venv/bin/activate
pip install -q -r requirements.txt

echo "OperatorX Voice Agent ishga tushmoqda..."
echo "Swagger: http://localhost:8000/docs"
echo "Status:  http://localhost:8000/api/v1/voice/status"
echo "Voices:  http://localhost:8000/api/v1/voice/voices"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
