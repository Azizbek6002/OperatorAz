"""
Super Admin endpointlari
"""

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from pathlib import Path
from typing import Literal
import shutil
import uuid

from app.core.auth import verify_super_admin
from app.services.voice_registry import voice_registry, MODELS_TTS_DIR
from app.schemas.operator import OperatorCreate
from app.services.operator_service import operator_service

router = APIRouter()


@router.get("/me")
async def admin_me(admin: str = Depends(verify_super_admin)):
    return {
        "username": admin,
        "role": "super_admin",
        "message": "Xush kelibsiz, Super Admin",
    }


# ---------- Voices ----------

@router.post("/voices/upload")
async def upload_voice(
    file: UploadFile = File(...),
    language: Literal["uz", "ru", "en"] = Form("uz"),
    gender: Literal["male", "female"] = Form("female"),
    admin: str = Depends(verify_super_admin),
):
    if not file.filename:
        raise HTTPException(400, "Fayl nomi yo'q")

    ext = Path(file.filename).suffix.lower()
    if ext not in (".wav", ".mp3", ".flac", ".ogg"):
        raise HTTPException(400, "Faqat .wav, .mp3, .flac, .ogg ruxsat etiladi")

    target_dir = MODELS_TTS_DIR / language / gender
    target_dir.mkdir(parents=True, exist_ok=True)

    safe_name = f"{uuid.uuid4().hex[:8]}_{Path(file.filename).stem}{ext}"
    target_path = target_dir / safe_name

    with target_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    voice_registry.refresh()

    voices = voice_registry.list_voices()
    uploaded = next((v for v in voices if safe_name in v["path"]), None)

    return {
        "message": "Fayl yuklandi",
        "path": str(target_path),
        "language": language,
        "gender": gender,
        "analysis": uploaded,
        "registry_status": voice_registry.get_status(),
    }


@router.get("/voices")
async def admin_list_voices(
    only_valid: bool = False,
    admin: str = Depends(verify_super_admin),
):
    voice_registry.refresh()
    return {
        "voices": voice_registry.list_voices(only_valid=only_valid),
        "status": voice_registry.get_status(),
    }


@router.post("/voices/refresh")
async def admin_refresh_voices(admin: str = Depends(verify_super_admin)):
    voice_registry.refresh()
    return voice_registry.get_status()


# ---------- Operators ----------

@router.post("/operators")
async def create_operator(
    payload: OperatorCreate,
    admin: str = Depends(verify_super_admin),
):
    """Yangi Operator yaratish"""
    return operator_service.create(payload)


@router.get("/operators")
async def list_operators(admin: str = Depends(verify_super_admin)):
    return {"operators": operator_service.list_operators()}


@router.get("/operators/{operator_id}")
async def get_operator(operator_id: str, admin: str = Depends(verify_super_admin)):
    op = operator_service.get(operator_id)
    if not op:
        raise HTTPException(404, "Operator topilmadi")
    return op


@router.post("/operators/{operator_id}/evaluate")
async def evaluate_operator(operator_id: str, admin: str = Depends(verify_super_admin)):
    """Baholash + hisobot generatsiya"""
    op = operator_service.evaluate(operator_id)
    if not op:
        raise HTTPException(404, "Operator topilmadi")
    report = operator_service.generate_report_markdown(operator_id)
    return {
        "operator": op,
        "report_markdown": report,
    }


@router.get("/operators/{operator_id}/report")
async def get_operator_report(operator_id: str, admin: str = Depends(verify_super_admin)):
    report = operator_service.generate_report_markdown(operator_id)
    if not report:
        raise HTTPException(404, "Operator yoki hisobot topilmadi")
    return {"report": report}
