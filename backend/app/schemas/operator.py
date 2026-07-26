from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime


class OperatorCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    language: Literal["uz", "ru", "en"] = "uz"
    gender: Literal["male", "female"] = "female"
    style: str = Field(default="natural", description="natural, formal, friendly, sales...")
    description: Optional[str] = None


class EvaluationScores(BaseModel):
    naturalness: float = Field(ge=0, le=100, default=0)
    pronunciation: float = Field(ge=0, le=100, default=0)
    emotion_style: float = Field(ge=0, le=100, default=0)
    stability: float = Field(ge=0, le=100, default=0)
    phone_quality: float = Field(ge=0, le=100, default=0)  # 8kHz
    latency: float = Field(ge=0, le=100, default=0)

    @property
    def total(self) -> float:
        weights = {
            "naturalness": 0.25,
            "pronunciation": 0.20,
            "emotion_style": 0.15,
            "stability": 0.15,
            "phone_quality": 0.15,
            "latency": 0.10,
        }
        return (
            self.naturalness * weights["naturalness"]
            + self.pronunciation * weights["pronunciation"]
            + self.emotion_style * weights["emotion_style"]
            + self.stability * weights["stability"]
            + self.phone_quality * weights["phone_quality"]
            + self.latency * weights["latency"]
        )


class OperatorEvaluation(BaseModel):
    scores: EvaluationScores
    strengths: List[str] = []
    weaknesses: List[str] = []
    recommendations: List[str] = []
    summary: str = ""
    evaluated_at: Optional[str] = None


class OperatorOut(BaseModel):
    id: str
    name: str
    language: str
    gender: str
    style: str
    description: Optional[str] = None
    status: Literal["draft", "training", "ready", "archived"] = "draft"
    reference_voices: List[str] = []
    evaluation: Optional[OperatorEvaluation] = None
    created_at: str
    updated_at: str
    version: str = "0.1.0"
