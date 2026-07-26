"""
STT Service — Nutqni matnga aylantirish
O'zbek, rus, ingliz.

Provider abstraksiyasi. faster-whisper yuklanganda avtomatik ishlaydi.
"""

from abc import ABC, abstractmethod
from typing import Literal, Optional
import logging
import tempfile
import os

logger = logging.getLogger(__name__)

Language = Literal["uz", "ru", "en"]


class BaseSTTProvider(ABC):
    @abstractmethod
    async def transcribe(self, audio_data: bytes, language: Language = "uz") -> str:
        pass

    @abstractmethod
    def is_available(self) -> bool:
        pass

    def get_name(self) -> str:
        return self.__class__.__name__


class PlaceholderSTTProvider(BaseSTTProvider):
    def is_available(self) -> bool:
        return True

    async def transcribe(self, audio_data: bytes, language: Language = "uz") -> str:
        return "[STT hali ulanmagan — placeholder. faster-whisper o'rnating]"


class FasterWhisperProvider(BaseSTTProvider):
    """
    faster-whisper.
    Model yuklanganda ishlaydi.
    """

    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self.model = None
        self._try_load()

    def _try_load(self):
        try:
            from faster_whisper import WhisperModel  # type: ignore
            # CPU uchun int8, GPU bo'lsa float16
            self.model = WhisperModel(
                self.model_size,
                device="cpu",
                compute_type="int8",
            )
            logger.info(f"faster-whisper ({self.model_size}) yuklandi")
        except Exception as e:
            self.model = None
            logger.warning(f"faster-whisper yuklanmadi: {e}")

    def is_available(self) -> bool:
        return self.model is not None

    async def transcribe(self, audio_data: bytes, language: Language = "uz") -> str:
        if not self.is_available():
            raise RuntimeError("faster-whisper modeli yuklanmagan")

        # Vaqtinchalik faylga yozamiz
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_data)
            tmp_path = tmp.name

        try:
            lang_map = {"uz": "uz", "ru": "ru", "en": "en"}
            segments, info = self.model.transcribe(
                tmp_path,
                language=lang_map.get(language, "uz"),
                beam_size=5,
            )
            text = " ".join([seg.text.strip() for seg in segments])
            return text.strip() or "[bo'sh]"
        finally:
            os.unlink(tmp_path)


def create_stt_provider() -> BaseSTTProvider:
    fw = FasterWhisperProvider(model_size="base")
    if fw.is_available():
        logger.info("STT provider: FasterWhisper")
        return fw
    logger.info("STT provider: Placeholder")
    return PlaceholderSTTProvider()


class STTService:
    def __init__(self, provider: Optional[BaseSTTProvider] = None):
        self.provider = provider or create_stt_provider()

    def set_provider(self, provider: BaseSTTProvider):
        self.provider = provider

    def reload(self):
        self.provider = create_stt_provider()

    async def transcribe(self, audio_data: bytes, language: Language = "uz") -> str:
        if not audio_data:
            raise ValueError("Audio ma'lumot bo'sh")
        if language not in ("uz", "ru", "en"):
            language = "uz"
        return await self.provider.transcribe(audio_data, language=language)

    def get_status(self) -> dict:
        return {
            "provider": self.provider.get_name(),
            "available": self.provider.is_available(),
            "supported_languages": ["uz", "ru", "en"],
        }


stt_service = STTService()
