from datetime import datetime, date
from pydantic import BaseModel


class MetricsSnapshotResponse(BaseModel):
    id: int
    model_name: str
    model_version: str
    snapshot_date: date
    accuracy: float | None
    f1_score: float | None
    avg_confidence: float | None
    unknown_rate: float | None
    feedback_agreement_rate: float | None
    total_predictions: int
    class_distribution: dict | None
    confidence_histogram: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}


class DriftAlertResponse(BaseModel):
    id: int
    model_name: str
    alert_type: str
    severity: str
    metric_name: str
    current_value: float
    baseline_value: float
    drift_magnitude: float
    is_resolved: bool
    triggered_retrain: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class RetrainingJobResponse(BaseModel):
    id: int
    model_name: str
    trigger_type: str
    trigger_alert_id: int | None
    status: str
    training_data_start: date | None
    training_data_end: date | None
    training_samples: int | None
    validation_metrics: dict | None
    previous_model_version: str | None
    new_model_version: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}
