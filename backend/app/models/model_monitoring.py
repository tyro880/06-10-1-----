from datetime import datetime, date

from sqlalchemy import String, Integer, Float, Boolean, Date, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ModelMetricsSnapshot(Base):
    __tablename__ = "model_metrics_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    model_name: Mapped[str] = mapped_column(String(100), index=True)
    model_version: Mapped[str] = mapped_column(String(50))
    snapshot_date: Mapped[date] = mapped_column(Date, index=True)
    accuracy: Mapped[float | None] = mapped_column(Float)
    f1_score: Mapped[float | None] = mapped_column(Float)
    avg_confidence: Mapped[float | None] = mapped_column(Float)
    unknown_rate: Mapped[float | None] = mapped_column(Float)
    feedback_agreement_rate: Mapped[float | None] = mapped_column(Float)
    total_predictions: Mapped[int] = mapped_column(Integer, default=0)
    class_distribution: Mapped[dict | None] = mapped_column(JSON)
    confidence_histogram: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class DriftAlert(Base):
    __tablename__ = "drift_alerts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    model_name: Mapped[str] = mapped_column(String(100), index=True)
    alert_type: Mapped[str] = mapped_column(String(50))
    severity: Mapped[str] = mapped_column(String(20))
    metric_name: Mapped[str] = mapped_column(String(100))
    current_value: Mapped[float] = mapped_column(Float)
    baseline_value: Mapped[float] = mapped_column(Float)
    drift_magnitude: Mapped[float] = mapped_column(Float)
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    triggered_retrain: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class RetrainingJob(Base):
    __tablename__ = "retraining_jobs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    model_name: Mapped[str] = mapped_column(String(100))
    trigger_type: Mapped[str] = mapped_column(String(50))
    trigger_alert_id: Mapped[int | None] = mapped_column(ForeignKey("drift_alerts.id"))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    training_data_start: Mapped[date | None] = mapped_column(Date)
    training_data_end: Mapped[date | None] = mapped_column(Date)
    training_samples: Mapped[int | None] = mapped_column(Integer)
    validation_metrics: Mapped[dict | None] = mapped_column(JSON)
    previous_model_version: Mapped[str | None] = mapped_column(String(50))
    new_model_version: Mapped[str | None] = mapped_column(String(50))
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
