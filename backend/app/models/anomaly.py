import enum
from datetime import datetime

from sqlalchemy import String, Integer, Float, Enum, DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AnomalySeverity(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AnomalyAlert(Base):
    __tablename__ = "anomaly_alerts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("sensor_devices.id"), index=True)
    reading_id: Mapped[int | None] = mapped_column(ForeignKey("sensor_readings.id"))
    anomaly_type: Mapped[str] = mapped_column(String(100))
    severity: Mapped[AnomalySeverity] = mapped_column(Enum(AnomalySeverity), default=AnomalySeverity.MEDIUM)
    description: Mapped[str] = mapped_column(Text)
    is_acknowledged: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
