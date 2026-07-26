#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"

echo ">>> Backend ishga tushirilmoqda..."
cd "$ROOT/backend"

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install -q -r requirements.txt

# Backendni fonda ishga tushiramiz
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

sleep 2
echo ""
echo "=============================================="
echo "  OperatorX tayyor!"
echo ""
echo "  Backend:   http://localhost:8000"
echo "  Swagger:   http://localhost:8000/docs"
echo "  Frontend:  frontend/index.html ni brauzerda oching"
echo ""
echo "  Token: opx-super-admin-token-7f3a9c2e1b8d4f6a"
echo "=============================================="
echo ""
echo "Frontendni ochish uchun:"
echo "  xdg-open frontend/index.html   # Linux"
echo "  open frontend/index.html       # Mac"
echo "  start frontend/index.html      # Windows"
echo ""
echo "To'xtatish: Ctrl+C"

wait $BACKEND_PID
