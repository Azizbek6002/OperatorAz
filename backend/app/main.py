"""
OperatorX — AI Operator ishlab chiqarish platformasi
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import voice, health, admin
from app.core.config import settings

app = FastAPI(
    title="OperatorX",
    description="Yuqori sifatli ovozli AI Operatorlarni yaratish platformasi. Super Admin only.",
    version=settings.VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(voice.router, prefix="/api/v1/voice", tags=["voice"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])


@app.get("/")
async def root():
    return {
        "service": "OperatorX",
        "status": "running",
        "version": settings.VERSION,
        "mode": "Super Admin only",
        "docs": "/docs",
        "admin": {
            "me": "GET /api/v1/admin/me",
            "upload_voice": "POST /api/v1/admin/voices/upload",
            "list_voices": "GET /api/v1/admin/voices",
            "create_operator": "POST /api/v1/admin/operators",
            "list_operators": "GET /api/v1/admin/operators",
            "evaluate": "POST /api/v1/admin/operators/{id}/evaluate",
            "report": "GET /api/v1/admin/operators/{id}/report",
        },
    }
