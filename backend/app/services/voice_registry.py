"""
Voice Registry — Yuklangan ovozlarni avtomatik topish va filtr qilish.

Foydalanuvchi `models/tts/{lang}/{gender}/` papkasiga .wav/.mp3 fayllarni
yuklaydi. Sistema faqat sifatli deb hisoblangan ovozlarni ishlatadi.
"""

from pathlib import Path
from typing import Dict, List, Optional, Literal
import wave
import os

Language = Literal["uz", "ru", "en"]
VoiceGender = Literal["male", "female"]


# Loyiha ildizi (backend/app/services → ../../../)
PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODELS_TTS_DIR = PROJECT_ROOT / "models" / "tts"
VOICES_DIR = PROJECT_ROOT / "voices"  # oddiy alternativ papka


class VoiceInfo:
    def __init__(
        self,
        path: Path,
        language: str,
        gender: str,
        name: str,
        duration_sec: float = 0.0,
        sample_rate: int = 0,
        channels: int = 0,
        quality_score: float = 0.0,
        is_valid: bool = False,
        reason: str = "",
    ):
        self.path = path
        self.language = language
        self.gender = gender
        self.name = name
        self.duration_sec = duration_sec
        self.sample_rate = sample_rate
        self.channels = channels
        self.quality_score = quality_score
        self.is_valid = is_valid
        self.reason = reason

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "language": self.language,
            "gender": self.gender,
            "path": str(self.path),
            "duration_sec": round(self.duration_sec, 2),
            "sample_rate": self.sample_rate,
            "channels": self.channels,
            "quality_score": round(self.quality_score, 2),
            "is_valid": self.is_valid,
            "reason": self.reason,
        }


class VoiceRegistry:
    """
    Ovozlarni skanerlash, sifatini baholash va eng yaxshilarini tanlash.
    """

    # Minimal talablar
    MIN_DURATION = 3.0          # kamida 3 soniya
    MAX_DURATION = 30.0         # 30 soniyadan oshmasin
    MIN_SAMPLE_RATE = 16000     # 16 kHz dan past bo'lmasin
    PREFERRED_SAMPLE_RATE = 22050
    MAX_CHANNELS = 2

    def __init__(self):
        self.voices: Dict[str, List[VoiceInfo]] = {}  # key: "uz_female"
        self._scan()

    def _scan(self):
        """Barcha ovozlarni qayta skanerlash"""
        self.voices = {}

        # 1. Strukturli papka: models/tts/{lang}/{gender}/*.wav
        if MODELS_TTS_DIR.exists():
            for lang_dir in MODELS_TTS_DIR.iterdir():
                if not lang_dir.is_dir():
                    continue
                lang = lang_dir.name
                if lang not in ("uz", "ru", "en"):
                    continue
                for gender_dir in lang_dir.iterdir():
                    if not gender_dir.is_dir():
                        continue
                    gender = gender_dir.name
                    if gender not in ("male", "female"):
                        continue
                    for audio_file in gender_dir.glob("*"):
                        if audio_file.suffix.lower() in (".wav", ".mp3", ".flac", ".ogg"):
                            info = self._analyze(audio_file, lang, gender)
                            key = f"{lang}_{gender}"
                            self.voices.setdefault(key, []).append(info)

        # 2. Oddiy papka: voices/uz_male_01.wav, voices/uz_female_speaker.wav
        if VOICES_DIR.exists():
            for audio_file in VOICES_DIR.glob("*"):
                if audio_file.suffix.lower() not in (".wav", ".mp3", ".flac", ".ogg"):
                    continue
                name = audio_file.stem.lower()
                lang, gender = self._parse_filename(name)
                if lang and gender:
                    info = self._analyze(audio_file, lang, gender)
                    key = f"{lang}_{gender}"
                    self.voices.setdefault(key, []).append(info)

        # Har bir guruhda sifat bo'yicha saralash
        for key in self.voices:
            self.voices[key].sort(key=lambda v: v.quality_score, reverse=True)

    def _parse_filename(self, name: str) -> tuple:
        """uz_male_01 → (uz, male)"""
        parts = name.replace("-", "_").split("_")
        lang = None
        gender = None
        for p in parts:
            if p in ("uz", "ru", "en"):
                lang = p
            if p in ("male", "female", "erkak", "ayol", "m", "f"):
                gender = "male" if p in ("male", "erkak", "m") else "female"
        return lang, gender

    def _analyze(self, path: Path, language: str, gender: str) -> VoiceInfo:
        """Audio faylni tahlil qilish va sifat ballini hisoblash"""
        name = path.stem
        try:
            if path.suffix.lower() != ".wav":
                # Hozircha faqat WAV to'liq tahlil qilinadi
                return VoiceInfo(
                    path=path,
                    language=language,
                    gender=gender,
                    name=name,
                    is_valid=False,
                    reason="Faqat .wav fayllar to'liq tekshiriladi (hozircha)",
                )

            with wave.open(str(path), "rb") as wf:
                channels = wf.getnchannels()
                sample_rate = wf.getframerate()
                n_frames = wf.getnframes()
                duration = n_frames / float(sample_rate) if sample_rate > 0 else 0

            # Sifat balli hisoblash
            score = 0.0
            reasons = []

            # Davomiylik
            if self.MIN_DURATION <= duration <= self.MAX_DURATION:
                score += 40
            elif duration < self.MIN_DURATION:
                reasons.append(f"juda qisqa ({duration:.1f}s < {self.MIN_DURATION}s)")
            else:
                reasons.append(f"juda uzun ({duration:.1f}s > {self.MAX_DURATION}s)")

            # Sample rate
            if sample_rate >= self.PREFERRED_SAMPLE_RATE:
                score += 30
            elif sample_rate >= self.MIN_SAMPLE_RATE:
                score += 15
            else:
                reasons.append(f"sample rate past ({sample_rate} < {self.MIN_SAMPLE_RATE})")

            # Kanallar
            if channels == 1:
                score += 20
            elif channels == 2:
                score += 10
            else:
                reasons.append(f"kanallar soni ({channels})")

            # Bonus: fayl nomi toza
            if len(name) > 2:
                score += 10

            is_valid = score >= 60 and duration >= self.MIN_DURATION

            return VoiceInfo(
                path=path,
                language=language,
                gender=gender,
                name=name,
                duration_sec=duration,
                sample_rate=sample_rate,
                channels=channels,
                quality_score=score,
                is_valid=is_valid,
                reason="; ".join(reasons) if reasons else "yaxshi",
            )

        except Exception as e:
            return VoiceInfo(
                path=path,
                language=language,
                gender=gender,
                name=name,
                is_valid=False,
                reason=f"o'qib bo'lmadi: {str(e)}",
            )

    def get_best_voice(
        self,
        language: Language = "uz",
        gender: VoiceGender = "female",
    ) -> Optional[VoiceInfo]:
        """Eng yaxshi sifatli ovozni qaytaradi"""
        key = f"{language}_{gender}"
        candidates = self.voices.get(key, [])
        valid = [v for v in candidates if v.is_valid]
        if valid:
            return valid[0]  # eng yuqori balli
        return None

    def list_voices(self, only_valid: bool = False) -> List[dict]:
        """Barcha ovozlarni ro'yxat qilib qaytaradi"""
        result = []
        for key, voices in sorted(self.voices.items()):
            for v in voices:
                if only_valid and not v.is_valid:
                    continue
                result.append(v.to_dict())
        return result

    def refresh(self):
        """Qayta skanerlash (yangi fayl yuklangandan keyin)"""
        self._scan()

    def get_status(self) -> dict:
        total = sum(len(v) for v in self.voices.values())
        valid = sum(1 for vs in self.voices.values() for v in vs if v.is_valid)
        return {
            "total_files": total,
            "valid_voices": valid,
            "by_language_gender": {
                key: {
                    "total": len(vs),
                    "valid": sum(1 for v in vs if v.is_valid),
                    "best": vs[0].name if vs and vs[0].is_valid else None,
                }
                for key, vs in sorted(self.voices.items())
            },
            "models_dir": str(MODELS_TTS_DIR),
            "voices_dir": str(VOICES_DIR),
        }


# Global instance
voice_registry = VoiceRegistry()
