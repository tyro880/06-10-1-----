from datetime import datetime

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class FusionInference(Base):
    __tablename__ = "fusion_inferences"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    diagnosis_id: Mapped[int] = mapped_column(ForeignKey("diagnoses.id"), unique=True, index=True)
    image_features: Mapped[dict | None] = mapped_column(JSON)
    env_features: Mapped[dict | None] = mapped_column(JSON)
    fusion_confidence: Mapped[float] = mapped_column(Float)
    image_only_confidence: Mapped[float] = mapped_column(Float)
    improvement_delta: Mapped[float] = mapped_column(Float)
    model_version: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
