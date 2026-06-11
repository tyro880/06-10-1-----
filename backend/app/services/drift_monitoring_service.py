from datetime import date, datetime, timedelta
import math

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.model_monitoring import ModelMetricsSnapshot, DriftAlert, RetrainingJob
from app.models.diagnosis import Diagnosis, DiagnosisStatus
from app.config import get_settings

settings = get_settings()

DRIFT_THRESHOLDS = {
    "accuracy_drop_pct": 5.0,
    "confidence_decay_pct": 10.0,
    "distribution_kl_threshold": 0.3,
    "unknown_rate_multiplier": 3.0,
}


async def compute_daily_snapshot(db: AsyncSession, model_name: str = "crop_classifier") -> ModelMetricsSnapshot:
    today = date.today()
    yesterday = today - timedelta(days=1)

    result = await db.execute(
        select(Diagnosis).where(
            Diagnosis.status == DiagnosisStatus.COMPLETED,
            func.date(Diagnosis.created_at) == yesterday,
        )
    )
    diagnoses = list(result.scalars().all())

    total = len(diagnoses)
    if total == 0:
        snapshot = ModelMetricsSnapshot(
            model_name=model_name,
            model_version="v2.0.0",
            snapshot_date=yesterday,
            total_predictions=0,
        )
        db.add(snapshot)
        await db.flush()
        await db.refresh(snapshot)
        return snapshot

    confidences = [d.top1_confidence for d in diagnoses if d.top1_confidence is not None]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

    unknown_count = sum(1 for d in diagnoses if d.is_unknown)
    unknown_rate = unknown_count / total

    feedback_diagnoses = [d for d in diagnoses if d.feedback_correct is not None]
    agreement_rate = None
    if feedback_diagnoses:
        correct = sum(1 for d in feedback_diagnoses if d.feedback_correct)
        agreement_rate = correct / len(feedback_diagnoses)

    class_dist = {}
    for d in diagnoses:
        if d.top1_disease:
            class_dist[d.top1_disease] = class_dist.get(d.top1_disease, 0) + 1

    conf_hist = {"0-0.2": 0, "0.2-0.4": 0, "0.4-0.6": 0, "0.6-0.8": 0, "0.8-1.0": 0}
    for c in confidences:
        if c < 0.2:
            conf_hist["0-0.2"] += 1
        elif c < 0.4:
            conf_hist["0.2-0.4"] += 1
        elif c < 0.6:
            conf_hist["0.4-0.6"] += 1
        elif c < 0.8:
            conf_hist["0.6-0.8"] += 1
        else:
            conf_hist["0.8-1.0"] += 1

    model_version = diagnoses[0].model_version if diagnoses else "v2.0.0"

    snapshot = ModelMetricsSnapshot(
        model_name=model_name,
        model_version=model_version,
        snapshot_date=yesterday,
        accuracy=agreement_rate,
        f1_score=agreement_rate,
        avg_confidence=avg_confidence,
        unknown_rate=unknown_rate,
        feedback_agreement_rate=agreement_rate,
        total_predictions=total,
        class_distribution=class_dist,
        confidence_histogram=conf_hist,
    )
    db.add(snapshot)
    await db.flush()
    await db.refresh(snapshot)
    return snapshot


async def detect_drift(db: AsyncSession, model_name: str = "crop_classifier") -> list[DriftAlert]:
    today = date.today()
    week_ago = today - timedelta(days=7)

    result = await db.execute(
        select(ModelMetricsSnapshot)
        .where(ModelMetricsSnapshot.model_name == model_name)
        .order_by(ModelMetricsSnapshot.snapshot_date.desc())
        .limit(14)
    )
    snapshots = list(result.scalars().all())
    if len(snapshots) < 2:
        return []

    latest = snapshots[0]
    baseline_snapshots = [s for s in snapshots[1:8]]
    if not baseline_snapshots:
        return []

    alerts = []

    # Accuracy drop
    if latest.accuracy is not None:
        baseline_accs = [s.accuracy for s in baseline_snapshots if s.accuracy is not None]
        if baseline_accs:
            baseline_avg = sum(baseline_accs) / len(baseline_accs)
            if baseline_avg > 0:
                drop_pct = (baseline_avg - latest.accuracy) / baseline_avg * 100
                if drop_pct > DRIFT_THRESHOLDS["accuracy_drop_pct"]:
                    alerts.append(DriftAlert(
                        model_name=model_name,
                        alert_type="accuracy_drop",
                        severity="high" if drop_pct > 10 else "medium",
                        metric_name="accuracy",
                        current_value=latest.accuracy,
                        baseline_value=baseline_avg,
                        drift_magnitude=drop_pct,
                    ))

    # Confidence decay
    if latest.avg_confidence is not None:
        baseline_confs = [s.avg_confidence for s in baseline_snapshots if s.avg_confidence is not None]
        if baseline_confs:
            baseline_avg = sum(baseline_confs) / len(baseline_confs)
            if baseline_avg > 0:
                decay_pct = (baseline_avg - latest.avg_confidence) / baseline_avg * 100
                if decay_pct > DRIFT_THRESHOLDS["confidence_decay_pct"]:
                    alerts.append(DriftAlert(
                        model_name=model_name,
                        alert_type="confidence_decay",
                        severity="high" if decay_pct > 20 else "medium",
                        metric_name="avg_confidence",
                        current_value=latest.avg_confidence,
                        baseline_value=baseline_avg,
                        drift_magnitude=decay_pct,
                    ))

    # Unknown rate spike
    if latest.unknown_rate is not None:
        baseline_unknowns = [s.unknown_rate for s in baseline_snapshots if s.unknown_rate is not None]
        if baseline_unknowns:
            baseline_avg = sum(baseline_unknowns) / len(baseline_unknowns)
            if baseline_avg > 0 and latest.unknown_rate > baseline_avg * DRIFT_THRESHOLDS["unknown_rate_multiplier"]:
                alerts.append(DriftAlert(
                    model_name=model_name,
                    alert_type="unknown_rate_spike",
                    severity="critical" if latest.unknown_rate > 0.3 else "high",
                    metric_name="unknown_rate",
                    current_value=latest.unknown_rate,
                    baseline_value=baseline_avg,
                    drift_magnitude=latest.unknown_rate / baseline_avg if baseline_avg > 0 else 0,
                ))

    for alert in alerts:
        db.add(alert)
    if alerts:
        await db.flush()

    return alerts


async def should_trigger_retrain(db: AsyncSession, alerts: list[DriftAlert]) -> bool:
    if not settings.auto_retrain_enabled:
        return False
    critical_or_high = [a for a in alerts if a.severity in ("critical", "high")]
    return len(critical_or_high) >= 1


async def create_retraining_job(
    db: AsyncSession, model_name: str, trigger_type: str, alert_id: int | None = None
) -> RetrainingJob:
    today = date.today()
    job = RetrainingJob(
        model_name=model_name,
        trigger_type=trigger_type,
        trigger_alert_id=alert_id,
        status="pending",
        training_data_start=today - timedelta(days=90),
        training_data_end=today,
    )
    db.add(job)
    await db.flush()
    await db.refresh(job)

    if alert_id:
        alert_result = await db.execute(select(DriftAlert).where(DriftAlert.id == alert_id))
        alert = alert_result.scalar_one_or_none()
        if alert:
            alert.triggered_retrain = True

    await db.flush()
    return job


async def get_metrics_history(
    db: AsyncSession, model_name: str = "crop_classifier", days: int = 30
) -> list[ModelMetricsSnapshot]:
    cutoff = date.today() - timedelta(days=days)
    result = await db.execute(
        select(ModelMetricsSnapshot)
        .where(ModelMetricsSnapshot.model_name == model_name, ModelMetricsSnapshot.snapshot_date >= cutoff)
        .order_by(ModelMetricsSnapshot.snapshot_date)
    )
    return list(result.scalars().all())


async def get_drift_alerts(db: AsyncSession, resolved: bool | None = None) -> list[DriftAlert]:
    query = select(DriftAlert).order_by(DriftAlert.created_at.desc()).limit(50)
    if resolved is not None:
        query = query.where(DriftAlert.is_resolved == resolved)
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_retraining_jobs(db: AsyncSession) -> list[RetrainingJob]:
    result = await db.execute(
        select(RetrainingJob).order_by(RetrainingJob.created_at.desc()).limit(20)
    )
    return list(result.scalars().all())
