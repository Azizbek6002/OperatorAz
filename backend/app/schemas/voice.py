from pydantic import BaseModel, Field
from typing import Optional, Literal


class VoiceRequest(BaseModel):
    text: str = Field(..., description="Foydalanuvchi matni")
    language: Literal["uz", "ru", "en"] = "uz"
    voice_gender: Literal["male", "female"] = "female"
    session_id: Optional[str] = None


class VoiceResponse(BaseModel):
    reply_text: str
    language: str
    voice_gender: str
    session_id: Optional[str] = None
    audio_url: Optional[str] = None
    plan: Optional[dict] = None
    reference_voice: Optional[str] = None
    history_len: Optional[int] = None


class TextToSpeechRequest(BaseModel):
    text: str
    language: Literal["uz", "ru", "en"] = "uz"
    voice_gender: Literal["male", "female"] = "female"
