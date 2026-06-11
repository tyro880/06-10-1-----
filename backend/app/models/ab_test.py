import enum
from datetime import datetime, date

from sqlalchemy import String, Integer, Float, Enum, DateTime, Date, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ABTestStatus(str, enum.Enum):
    DRAFT = "draft"
    RUNNING = "running"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ABTest(Base):
    __tablename__ = "ab_tests"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(200), unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    model_a_version: Mapped[str] = mapped_column(String(50))
    model_b_version: Mapped[str] = mapped_column(String(50))
    traffic_split: Mapped[float] = mapped_column(Float, default=0.5)
    status: Mapped[ABTestStatus] = mapped_column(Enum(ABTestStatus), default=ABTestStatus.DRAFT)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ABTestResult(Base):
    __tablename__ = "ab_test_results"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    test_id: Mapped[int] = mapped_column(ForeignKey("ab_tests.id"), index=True)
    diagnosis_id: Mapped[int] = mapped_column(ForeignKey("diagnoses.id"))
    group: Mapped[str] = mapped_column(String(10))
    is_correct: Mapped[bool | None] = mapped_column(default=None)
    confidence: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
