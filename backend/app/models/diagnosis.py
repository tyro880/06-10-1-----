import enum
from datetime import datetime

from sqlalchemy import String, Integer, Float, Boolean, Enum, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DiagnosisStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    image_url: Mapped[str] = mapped_column(String(500))
    original_filename: Mapped[str] = mapped_column(String(255))
    status: Mapped[DiagnosisStatus] = mapped_column(Enum(DiagnosisStatus), default=DiagnosisStatus.PENDING)
    top1_disease: Mapped[str | None] = mapped_column(String(200))
    top1_confidence: Mapped[float | None] = mapped_column(Float)
    top2_disease: Mapped[str | None] = mapped_column(String(200))
    top2_confidence: Mapped[float | None] = mapped_column(Float)
    top3_disease: Mapped[str | None] = mapped_column(String(200))
    top3_confidence: Mapped[float | None] = mapped_column(Float)
    inference_time_ms: Mapped[int | None] = mapped_column(Integer)
    model_version: Mapped[str | None] = mapped_column(String(50))
    ab_group: Mapped[str | None] = mapped_column(String(10))
    feedback_correct: Mapped[bool | None] = mapped_column(default=None)
    feedback_disease: Mapped[str | None] = mapped_column(String(200))
    is_unknown: Mapped[bool] = mapped_column(Boolean, default=False)
    unknown_confidence_threshold: Mapped[float | None] = mapped_column(Float)
    fusion_model_used: Mapped[bool] = mapped_column(Boolean, default=False)
    sensor_device_id: Mapped[int | None] = mapped_column(ForeignKey("sensor_devices.id"))
    environmental_context: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="diagnoses")
    report = relationship("DiagnosisReport", back_populates="diagnosis", uselist=False)
