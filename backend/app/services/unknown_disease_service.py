from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.unknown_disease import UnknownDiseaseSubmission
from app.models.user import User, UserRole
from app.core.exceptions import NotFoundException, ForbiddenException


async def submit_unknown(db: AsyncSession, user: User, diagnosis_id: int, data: dict) -> UnknownDiseaseSubmission:
    submission = UnknownDiseaseSubmission(
        diagnosis_id=diagnosis_id,
        submitted_by=user.id,
        proposed_name=data.get("proposed_name"),
        description=data.get("description"),
    )
    db.add(submission)
    await db.flush()
    await db.refresh(submission)
    return submission


async def list_unknown_submissions(
    db: AsyncSession, status: str | None = None, page: int = 1, page_size: int = 20
) -> tuple[list[UnknownDiseaseSubmission], int]:
    query = select(UnknownDiseaseSubmission)
    count_query = select(func.count()).select_from(UnknownDiseaseSubmission)
    if status:
        query = query.where(UnknownDiseaseSubmission.status == status)
        count_query = count_query.where(UnknownDiseaseSubmission.status == status)
    total = (await db.execute(count_query)).scalar()
    result = await db.execute(
        query.order_by(UnknownDiseaseSubmission.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(result.scalars().all()), total


async def review_submission(
    db: AsyncSession, submission_id: int, reviewer: User, status: str, expert_notes: str | None = None
) -> UnknownDiseaseSubmission:
    if reviewer.role not in (UserRole.EXPERT, UserRole.ADMIN):
        raise ForbiddenException("Only experts or admins can review submissions")

    result = await db.execute(
        select(UnknownDiseaseSubmission).where(UnknownDiseaseSubmission.id == submission_id)
    )
    submission = result.scalar_one_or_none()
    if not submission:
        raise NotFoundException("Submission not found")

    submission.status = status
    submission.reviewed_by = reviewer.id
    submission.reviewed_at = datetime.utcnow()
    if expert_notes:
        submission.expert_notes = expert_notes

    await db.flush()
    await db.refresh(submission)
    return submission
