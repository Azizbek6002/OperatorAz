"""
TTS Service — Matnni ovozga aylantirish
O'zbek (male/female), Rus, Ingliz tillarini qo'llab-quvvatlaydi.

Provider abstraksiyasi + Voice Registry.
Real model (Coqui XTTS) yuklanganda avtomatik ishga tushadi.
"""

from abc import ABC, abstractmethod
from typing import Literal, Optional
import io
import wave
import logging

from app.services.voice_registry import voice_registry

logger = logging.getLogger(__name__)

Language = Literal["uz", "ru", "en"]
VoiceGender = Literal["male", "female"]


class BaseTTSProvider(ABC):
    @abstractmethod
    async def synthesize(
        self,
        text: str,
        language: Language = "uz",
        voice_gender: VoiceGender = "female",
        sample_rate: int = 22050,
    ) -> bytes:
        pass

    @abstractmethod
    def is_available(self) -> bool:
        pass

    def get_name(self) -> str:
        return self.__class__.__name__


class PlaceholderTTSProvider(BaseTTSProvider):
    """Test uchun jim WAV qaytaradi."""

    def is_available(self) -> bool:
        return True

    async def synthesize(
        self,
        text: str,
        language: Language = "uz",
        voice_gender: VoiceGender = "female",
        sample_rate: int = 22050,
    ) -> bytes:
        duration_sec = 0.5
        n_samples = int(sample_rate * duration_sec)
        audio_data = b"\x00\x00" * n_samples
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(audio_data)
        return buffer.getvalue()


class CoquiXTTSProvider(BaseTTSProvider):
    """
    Coqui XTTS-v2.
    Model yuklangandan keyin ishlaydi.
    Reference ovoz Voice Registry dan olinadi.
    """

    def __init__(self, model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"):
        self.model_name = model_name
        self.model = None
        self._try_load()

    def _try_load(self):
        try:
            from TTS.api import TTS  # type: ignore
            # GPU bo'lsa gpu=True, yo'qsa cpu
            self.model = TTS(self.model_name, progress_bar=False)
            logger.info("Coqui XTTS modeli muvaffaqiyatli yuklandi")
        except Exception as e:
            self.model = None
            logger.warning(f"Coqui XTTS yuklanmadi (bu normal agar model o'rnatilmagan bo'lsa): {e}")

    def is_available(self) -> bool:
        return self.model is not None

    async def synthesize(
        self,
        text: str,
        language: Language = "uz",
        voice_gender: VoiceGender = "female",
        sample_rate: int = 22050,
    ) -> bytes:
        if not self.is_available():
            raise RuntimeError(
                "Coqui XTTS modeli yuklanmagan. "
                "pip install TTS && model yuklang."
            )

        voice = voice_registry.get_best_voice(language=language, gender=voice_gender)
        if not voice:
            raise RuntimeError(
                f"'{language}_{voice_gender}' uchun sifatli reference ovoz topilmadi. "
                f"models/tts/{language}/{voice_gender}/ papkasiga .wav (kamida 3s) yuklang."
            )

        # XTTS language code mapping
        lang_map = {"uz": "uz", "ru": "ru", "en": "en"}
        xtts_lang = lang_map.get(language, "en")

        try:
            # Coqui TTS sinxron ishlaydi, shuning uchun to'g'ridan-to'g'ri chaqiramiz
            wav = self.model.tts(
                text=text,
                speaker_wav=str(voice.path),
                language=xtts_lang,
            )
            # wav — list[float] yoki numpy. Uni bytes ga aylantiramiz
            import numpy as np
            audio = np.array(wav, dtype=np.float32)
            # 16-bit PCM
            audio_int16 = (audio * 32767).astype(np.int16)
            buffer = io.BytesIO()
            with wave.open(buffer, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(audio_int16.tobytes())
            return buffer.getvalue()
        except Exception as e:
            raise RuntimeError(f"TTS sintez xatosi: {e}") from e


class ElevenLabsProvider(BaseTTSProvider):
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key

    def is_available(self) -> bool:
        return bool(self.api_key)

    async def synthesize(
        self,
        text: str,
        language: Language = "uz",
        voice_gender: VoiceGender = "female",
        sample_rate: int = 22050,
    ) -> bytes:
        raise NotImplementedError("ElevenLabs hali ulanmagan")


def create_tts_provider() -> BaseTTSProvider:
    """
    Eng yaxshi mavjud providerni tanlaydi.
    1. Coqui XTTS (agar model yuklangan bo'lsa)
    2. Placeholder (fallback)
    """
    coqui = CoquiXTTSProvider()
    if coqui.is_available():
        logger.info("TTS provider: CoquiXTTS")
        return coqui
    logger.info("TTS provider: Placeholder (Coqui topilmadi)")
    return PlaceholderTTSProvider()


class TTSService:
    def __init__(self, provider: Optional[BaseTTSProvider] = None):
        self.provider = provider or create_tts_provider()

    def set_provider(self, provider: BaseTTSProvider):
        self.provider = provider

    def reload(self):
        """Model yoki ovozlar o'zgarganda qayta yuklash"""
        voice_registry.refresh()
        self.provider = create_tts_provider()

    async def synthesize(
        self,
        text: str,
        language: Language = "uz",
        voice_gender: VoiceGender = "female",
        sample_rate: int = 22050,
    ) -> bytes:
        if not text or not text.strip():
            raise ValueError("Matn bo'sh bo'lishi mumkin emas")
        if language not in ("uz", "ru", "en"):
            language = "uz"
        if voice_gender not in ("male", "female"):
            voice_gender = "female"
        return await self.provider.synthesize(
            text=text.strip(),
            language=language,
            voice_gender=voice_gender,
            sample_rate=sample_rate,
        )

    def get_status(self) -> dict:
        return {
            "provider": self.provider.get_name(),
            "available": self.provider.is_available(),
            "supported_languages": ["uz", "ru", "en"],
            "supported_voices": ["male", "female"],
            "voice_registry": voice_registry.get_status(),
        }


tts_service = TTSService()
