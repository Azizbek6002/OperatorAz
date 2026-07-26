"""
Ovozli agent API endpointlari
"""

from fastapi import APIRouter, UploadFile, File, Form, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
import io

from app.schemas.voice import VoiceRequest, VoiceResponse, TextToSpeechRequest
from app.services.agent import VoiceAgent
from app.services.voice_registry import voice_registry

router = APIRouter()
agent = VoiceAgent()


@router.get("/status")
async def voice_status():
    """TTS / STT / Agent / Voice Registry holatini ko'rsatadi"""
    return agent.get_status()


@router.get("/voices")
async def list_voices(only_valid: bool = False):
    """
    Yuklangan ovozlarni ro'yxat qiladi.
    only_valid=true — faqat sifatli ovozlarni ko'rsatadi.
    """
    voice_registry.refresh()
    return {
        "voices": voice_registry.list_voices(only_valid=only_valid),
        "status": voice_registry.get_status(),
    }


@router.post("/voices/refresh")
async def refresh_voices():
    """Yangi yuklangan ovozlarni qayta skanerlash"""
    voice_registry.refresh()
    return voice_registry.get_status()


@router.post("/chat", response_model=VoiceResponse)
async def text_chat(request: VoiceRequest):
    result = await agent.process_text(
        text=request.text,
        language=request.language,
        voice_gender=request.voice_gender,
        session_id=request.session_id,
    )
    return result


@router.post("/tts")
async def text_to_speech(request: TextToSpeechRequest):
    audio_bytes = await agent.synthesize_speech(
        text=request.text,
        language=request.language,
        voice_gender=request.voice_gender,
    )
    return StreamingResponse(
        io.BytesIO(audio_bytes),
        media_type="audio/wav",
        headers={"Content-Disposition": "attachment; filename=speech.wav"},
    )


@router.post("/stt")
async def speech_to_text(
    file: UploadFile = File(...),
    language: str = Form("uz"),
):
    audio_data = await file.read()
    text = await agent.transcribe(audio_data, language=language)
    return {"text": text, "language": language}


@router.websocket("/ws/{session_id}")
async def voice_websocket(websocket: WebSocket, session_id: str):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_bytes()
            await websocket.send_json({
                "type": "status",
                "message": "Ovoz qabul qilindi. Real-time pipeline hali ulanmagan.",
                "session_id": session_id,
            })
    except WebSocketDisconnect:
        print(f"Session {session_id} uzildi")
