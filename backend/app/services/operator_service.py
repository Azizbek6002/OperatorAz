"""
Operator ishlab chiqarish servisi.
Hozircha fayl asosida (JSON). Keyinroq DB ga o'tamiz.
"""

from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import uuid

from app.schemas.operator import (
    OperatorCreate,
    OperatorOut,
    OperatorEvaluation,
    EvaluationScores,
)
from app.services.voice_registry import voice_registry

PROJECT_ROOT = Path(__file__).resolve().parents[3]
OPERATORS_DIR = PROJECT_ROOT / "operators"
OPERATORS_DIR.mkdir(exist_ok=True)


class OperatorService:
    def __init__(self):
        self.operators_dir = OPERATORS_DIR

    def _path(self, operator_id: str) -> Path:
        return self.operators_dir / f"{operator_id}.json"

    def _save(self, data: dict):
        path = self._path(data["id"])
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _load(self, operator_id: str) -> Optional[dict]:
        path = self._path(operator_id)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def list_operators(self) -> List[dict]:
        result = []
        for f in sorted(self.operators_dir.glob("*.json")):
            try:
                result.append(json.loads(f.read_text(encoding="utf-8")))
            except Exception:
                continue
        return result

    def get(self, operator_id: str) -> Optional[dict]:
        return self._load(operator_id)

    def create(self, payload: OperatorCreate) -> dict:
        # Mavjud sifatli ovozlarni bog'lash
        best = voice_registry.get_best_voice(language=payload.language, gender=payload.gender)
        reference_voices = []
        if best:
            reference_voices.append(best.name)

        # Barcha yaroqli ovozlarni ham qo'shamiz
        all_voices = voice_registry.list_voices(only_valid=True)
        for v in all_voices:
            if v["language"] == payload.language and v["gender"] == payload.gender:
                if v["name"] not in reference_voices:
                    reference_voices.append(v["name"])

        now = datetime.utcnow().isoformat() + "Z"
        op_id = str(uuid.uuid4())

        data = {
            "id": op_id,
            "name": payload.name,
            "language": payload.language,
            "gender": payload.gender,
            "style": payload.style,
            "description": payload.description,
            "status": "draft",
            "reference_voices": reference_voices,
            "evaluation": None,
            "created_at": now,
            "updated_at": now,
            "version": "0.1.0",
        }
        self._save(data)
        return data

    def evaluate(self, operator_id: str) -> Optional[dict]:
        """
        Oddiy baholash (hozircha qoida asosida).
        Keyinroq real audio tahlil + inson bahosi qo'shiladi.
        """
        data = self._load(operator_id)
        if not data:
            return None

        # Reference ovozlar soniga qarab oddiy ball
        voice_count = len(data.get("reference_voices", []))
        has_voices = voice_count > 0

        scores = EvaluationScores(
            naturalness=70.0 if has_voices else 20.0,
            pronunciation=65.0 if has_voices else 15.0,
            emotion_style=60.0 if has_voices else 10.0,
            stability=55.0 if has_voices else 10.0,
            phone_quality=50.0 if has_voices else 5.0,
            latency=80.0,  # kod darajasida yaxshi
        )

        strengths = []
        weaknesses = []
        recommendations = []

        if has_voices:
            strengths.append(f"{voice_count} ta sifatli reference ovoz bog'langan")
            strengths.append(f"Til: {data['language']}, Gender: {data['gender']}")
            if voice_count >= 2:
                strengths.append("Bir nechta reference ovoz bor — stabililik yaxshiroq bo'ladi")
        else:
            weaknesses.append("Hech qanday sifatli reference ovoz topilmadi")
            recommendations.append(
                f"models/tts/{data['language']}/{data['gender']}/ papkasiga kamida 3 soniyalik toza .wav yuklang"
            )

        if scores.phone_quality < 60:
            weaknesses.append("Telefon liniyasi (8kHz) sifati hali past baholangan")
            recommendations.append("Telefon sifatidagi audio namunalar qo'shing")

        if scores.naturalness < 75:
            recommendations.append("Uzunroq va tabiiy gapirilgan audio namunalar qo'shing")

        total = scores.total
        if total >= 75:
            summary = "Yaxshi darajada. Sotuvga chiqarish uchun biroz yaxshilash mumkin."
            data["status"] = "ready"
        elif total >= 50:
            summary = "O'rtacha. Qo'shimcha sifatli audio va testlar kerak."
            data["status"] = "draft"
        else:
            summary = "Hali tayyor emas. Asosiy reference ovozlarni yuklang."
            data["status"] = "draft"

        evaluation = OperatorEvaluation(
            scores=scores,
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=recommendations,
            summary=summary,
            evaluated_at=datetime.utcnow().isoformat() + "Z",
        )

        data["evaluation"] = evaluation.model_dump()
        data["updated_at"] = datetime.utcnow().isoformat() + "Z"
        self._save(data)
        return data

    def generate_report_markdown(self, operator_id: str) -> Optional[str]:
        data = self._load(operator_id)
        if not data:
            return None

        ev = data.get("evaluation")
        if not ev:
            # Avval bahola
            data = self.evaluate(operator_id)
            if not data:
                return None
            ev = data.get("evaluation")

        scores = ev["scores"]
        total = (
            scores["naturalness"] * 0.25
            + scores["pronunciation"] * 0.20
            + scores["emotion_style"] * 0.15
            + scores["stability"] * 0.15
            + scores["phone_quality"] * 0.15
            + scores["latency"] * 0.10
        )

        md = f"""# Operator Baholash Hisoboti

**Operator nomi:** {data['name']}  
**ID:** `{data['id']}`  
**Til:** {data['language']}  
**Gender:** {data['gender']}  
**Uslub:** {data['style']}  
**Status:** {data['status']}  
**Versiya:** {data['version']}  
**Yaratilgan:** {data['created_at']}  
**Baholangan:** {ev.get('evaluated_at', '-')}

---

## Umumiy ball: **{total:.1f} / 100**

| Mezon                  | Ball   | Vazn  |
|------------------------|--------|-------|
| Tabiiylik              | {scores['naturalness']:.0f} | 25% |
| Aniqlik (talaffuz)     | {scores['pronunciation']:.0f} | 20% |
| Emotsiya / uslub       | {scores['emotion_style']:.0f} | 15% |
| Stabililik             | {scores['stability']:.0f} | 15% |
| Telefon sifati (8kHz)  | {scores['phone_quality']:.0f} | 15% |
| Tezlik / kechikish     | {scores['latency']:.0f} | 10% |

---

## Kuchli tomonlar
"""
        for s in ev.get("strengths", []):
            md += f"- {s}\n"
        if not ev.get("strengths"):
            md += "- Hali aniqlanmagan\n"

        md += "\n## Zaif tomonlar\n"
        for w in ev.get("weaknesses", []):
            md += f"- {w}\n"
        if not ev.get("weaknesses"):
            md += "- Aniqlanmagan\n"

        md += "\n## Tavsiyalar\n"
        for r in ev.get("recommendations", []):
            md += f"- {r}\n"
        if not ev.get("recommendations"):
            md += "- -\n"

        md += f"""
---

## Xulosa

{ev.get('summary', '')}

---

## Reference ovozlar

"""
        for v in data.get("reference_voices", []):
            md += f"- {v}\n"
        if not data.get("reference_voices"):
            md += "- Yo'q\n"

        md += f"""
---

*Bu hisobot OperatorX platformasi tomonidan avtomatik generatsiya qilingan.*  
*Keyingi qadam: sifatli audio qo'shish va qayta baholash.*
"""
        # Hisobotni ham saqlaymiz
        report_path = self.operators_dir / f"{operator_id}_report.md"
        report_path.write_text(md, encoding="utf-8")
        return md


operator_service = OperatorService()
