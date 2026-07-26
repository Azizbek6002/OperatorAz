"""
VoiceAgent — asosiy ovozli AI agent
STT + (LLM) + TTS pipeline.
"""

from typing import Optional, Dict, Any, List
import uuid
from datetime import datetime

from app.services.tts import tts_service
from app.services.stt import stt_service
from app.services.voice_registry import voice_registry


class VoiceAgent:
    def __init__(self):
        # session_id → {"history": [...], "language": ..., "voice_gender": ...}
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def _get_or_create_session(
        self,
        session_id: Optional[str],
        language: str,
        voice_gender: str,
    ) -> str:
        if not session_id or session_id not in self.sessions:
            session_id = session_id or str(uuid.uuid4())
            self.sessions[session_id] = {
                "history": [],
                "language": language,
                "voice_gender": voice_gender,
                "created_at": datetime.utcnow().isoformat(),
            }
        return session_id

    def _build_reply(self, text: str, language: str, voice_gender: str) -> str:
        """
        Oddiy qoida asosidagi javob.
        Keyinroq haqiqiy LLM (OpenAI/Claude/local) bilan almashtiriladi.
        """
        text_lower = text.lower().strip()

        # Oddiy intentlar
        greetings = ["salom", "assalom", "hello", "hi", "привет", "здравствуй"]
        if any(g in text_lower for g in greetings):
            replies = {
                "uz": {
                    "male": "Assalomu alaykum! Men OperatorX ovozli agentiman. Sizga qanday yordam bera olaman?",
                    "female": "Assalomu alaykum! Men OperatorX ovozli agentiman. Sizga qanday yordam bera olaman?",
                },
                "ru": {
                    "male": "Здравствуйте! Я голосовой агент OperatorX. Чем могу помочь?",
                    "female": "Здравствуйте! Я голосовой агент OperatorX. Чем могу помочь?",
                },
                "en": {
                    "male": "Hello! I am the OperatorX voice agent. How can I help you?",
                    "female": "Hello! I am the OperatorX voice agent. How can I help you?",
                },
            }
            return replies.get(language, replies["uz"]).get(voice_gender, replies["uz"]["female"])

        # Default
        defaults = {
            "uz": {
                "male": f"Tushundim. Siz dedingiz: «{text}». Hozircha men oddiy rejimdaman. Tez orada to'liq AI ulanadi.",
                "female": f"Tushundim. Siz dedingiz: «{text}». Hozircha men oddiy rejimdaman. Tez orada to'liq AI ulanadi.",
            },
            "ru": {
                "male": f"Понял. Вы сказали: «{text}». Пока я в простом режиме. Скоро подключится полноценный ИИ.",
                "female": f"Понял. Вы сказали: «{text}». Пока я в простом режиме. Скоро подключится полноценный ИИ.",
            },
            "en": {
                "male": f"Got it. You said: «{text}». I am currently in simple mode. Full AI will be connected soon.",
                "female": f"Got it. You said: «{text}». I am currently in simple mode. Full AI will be connected soon.",
            },
        }
        return defaults.get(language, defaults["uz"]).get(voice_gender, defaults["uz"]["female"])

    async def process_text(
        self,
        text: str,
        language: str = "uz",
        voice_gender: str = "female",
        session_id: Optional[str] = None,
    ) -> dict:
        lang = language if language in ("uz", "ru", "en") else "uz"
        gender = voice_gender if voice_gender in ("male", "female") else "female"

        session_id = self._get_or_create_session(session_id, lang, gender)
        session = self.sessions[session_id]

        # Tarixga yozish
        session["history"].append({
            "role": "user",
            "text": text,
            "ts": datetime.utcnow().isoformat(),
        })

        reply = self._build_reply(text, lang, gender)

        session["history"].append({
            "role": "assistant",
            "text": reply,
            "ts": datetime.utcnow().isoformat(),
        })

        best_voice = voice_registry.get_best_voice(language=lang, gender=gender)

        return {
            "reply_text": reply,
            "language": lang,
            "voice_gender": gender,
            "session_id": session_id,
            "audio_url": None,
            "plan": None,
            "reference_voice": best_voice.name if best_voice else None,
            "history_len": len(session["history"]),
        }

    async def synthesize_speech(
        self,
        text: str,
        language: str = "uz",
        voice_gender: str = "female",
    ) -> bytes:
        return await tts_service.synthesize(
            text=text,
            language=language,  # type: ignore
            voice_gender=voice_gender,  # type: ignore
        )

    async def transcribe(self, audio_data: bytes, language: str = "uz") -> str:
        return await stt_service.transcribe(audio_data, language=language)  # type: ignore

    def get_session(self, session_id: str) -> Optional[dict]:
        return self.sessions.get(session_id)

    def get_status(self) -> dict:
        return {
            "tts": tts_service.get_status(),
            "stt": stt_service.get_status(),
            "llm": {
                "status": "rule_based",
                "provider": "internal",
                "note": "Haqiqiy LLM keyinroq ulanadi",
            },
            "voice_registry": voice_registry.get_status(),
            "active_sessions": len(self.sessions),
        }
