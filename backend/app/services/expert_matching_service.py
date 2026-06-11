from datetime import datetime, timezone

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.expert_profile import ExpertProfile, ConsultationMetrics
from app.models.consultation import Consultation, ConsultationStatus
from app.models.user import User, UserRole
from app.core.exceptions import NotFoundException


async def get_or_create_profile(db: AsyncSession, user: User) -> ExpertProfile:
    result = await db.execute(
        select(ExpertProfile).where(ExpertProfile.user_id == user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        profile = ExpertProfile(user_id=user.id)
        db.add(profile)
        await db.flush()
        await db.refresh(profile)
    return profile


async def update_profile(db: AsyncSession, user: User, data: dict) -> ExpertProfile:
    profile = await get_or_create_profile(db, user)
    for key, value in data.items():
        if hasattr(profile, key) and value is not None:
            setattr(profile, key, value)
    profile.last_active_at = datetime.now(timezone.utc)
    await db.flush()
    await db.refresh(profile)
    return profile


async def find_best_expert(db: AsyncSession, consultation: Consultation) -> User | None:
    """
    Score experts by: tag match (0.4), region match (0.2), response speed (0.2), availability (0.2).
    Returns highest-scoring available expert.
    """
    profiles_result = await db.execute(
        select(ExpertProfile).where(ExpertProfile.is_available == True)
    )
    profiles = list(profiles_result.scalars().all())
    if not profiles:
        return None

    from app.models.diagnosis import Diagnosis
    disease_category = None
    crop = None
    if consultation.diagnosis_id:
        diag_result = await db.execute(
            select(Diagnosis).where(Diagnosis.id == consultation.diagnosis_id)
        )
        diag = diag_result.scalar_one_or_none()
        if diag and diag.top1_disease:
            disease_category = diag.top1_disease

    farmer_result = await db.execute(select(User).where(User.id == consultation.farmer_id))
    farmer = farmer_result.scalar_one_or_none()
    farmer_region = farmer.region if farmer else None

    active_counts = {}
    for profile in profiles:
        count_result = await db.execute(
            select(func.count()).select_from(Consultation).where(
                Consultation.expert_id == profile.user_id,
                Consultation.status.in_([ConsultationStatus.ACCEPTED, ConsultationStatus.ACTIVE])
            )
        )
        active_counts[profile.user_id] = count_result.scalar() or 0

    scored = []
    for profile in profiles:
        if active_counts.get(profile.user_id, 0) >= profile.max_concurrent:
            continue

        score = 0.0

        # Tag match (0.4)
        tags = profile.specialization_tags or []
        topic_lower = (consultation.topic or "").lower()
        tag_matches = sum(1 for tag in tags if tag.lower() in topic_lower or (disease_category and tag.lower() in disease_category.lower()))
        if tags:
            score += 0.4 * min(1.0, tag_matches / max(1, len(tags) * 0.3))

        # Region match (0.2)
        regions = profile.regions_served or []
        if farmer_region and any(farmer_region in r for r in regions):
            score += 0.2

        # Response speed (0.2) - lower avg_response = higher score
        if profile.avg_response_minutes > 0:
            speed_score = max(0, 1.0 - profile.avg_response_minutes / 120.0)
            score += 0.2 * speed_score
        else:
            score += 0.1

        # Availability (0.2) - fewer active = higher score
        active = active_counts.get(profile.user_id, 0)
        avail_score = max(0, 1.0 - active / profile.max_concurrent)
        score += 0.2 * avail_score

        scored.append((profile.user_id, score))

    if not scored:
        return None

    scored.sort(key=lambda x: x[1], reverse=True)
    best_user_id = scored[0][0]
    best_score = scored[0][1]

    if best_score < 0.1:
        return None

    user_result = await db.execute(select(User).where(User.id == best_user_id))
    return user_result.scalar_one_or_none()


async def record_consultation_metrics(db: AsyncSession, consultation: Consultation):
    response_minutes = None
    resolution_minutes = None

    if consultation.created_at and consultation.started_at:
        delta = consultation.started_at - consultation.created_at
        response_minutes = delta.total_seconds() / 60.0

    if consultation.started_at and consultation.ended_at:
        delta = consultation.ended_at - consultation.started_at
        resolution_minutes = delta.total_seconds() / 60.0

    metrics = ConsultationMetrics(
        consultation_id=consultation.id,
        response_time_minutes=response_minutes,
        resolution_time_minutes=resolution_minutes,
    )
    db.add(metrics)

    if consultation.expert_id:
        profile_result = await db.execute(
            select(ExpertProfile).where(ExpertProfile.user_id == consultation.expert_id)
        )
        profile = profile_result.scalar_one_or_none()
        if profile:
            profile.total_consultations += 1
            if response_minutes is not None:
                total = profile.total_consultations
                profile.avg_response_minutes = (
                    (profile.avg_response_minutes * (total - 1) + response_minutes) / total
                )
            if resolution_minutes is not None:
                total = profile.total_consultations
                profile.avg_resolution_minutes = (
                    (profile.avg_resolution_minutes * (total - 1) + resolution_minutes) / total
                )

    await db.flush()


async def rate_consultation(db: AsyncSession, consultation_id: int, rating: int, feedback: str | None = None):
    result = await db.execute(
        select(ConsultationMetrics).where(ConsultationMetrics.consultation_id == consultation_id)
    )
    metrics = result.scalar_one_or_none()
    if not metrics:
        metrics = ConsultationMetrics(consultation_id=consultation_id)
        db.add(metrics)
    metrics.farmer_rating = rating
    metrics.farmer_feedback = feedback

    consult_result = await db.execute(
        select(Consultation).where(Consultation.id == consultation_id)
    )
    consultation = consult_result.scalar_one_or_none()
    if consultation and consultation.expert_id:
        profile_result = await db.execute(
            select(ExpertProfile).where(ExpertProfile.user_id == consultation.expert_id)
        )
        profile = profile_result.scalar_one_or_none()
        if profile:
            total = profile.total_consultations or 1
            profile.satisfaction_score = (
                (profile.satisfaction_score * (total - 1) + rating) / total
            )

    await db.flush()
