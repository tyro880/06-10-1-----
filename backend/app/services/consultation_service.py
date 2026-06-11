from datetime import datetime, timezone

from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.consultation import Consultation, ConsultationMessage, ConsultationStatus, MessageType
from app.models.user import User, UserRole
from app.core.exceptions import NotFoundException, ForbiddenException

settings = get_settings()


async def create_consultation(db: AsyncSession, farmer: User, data: dict) -> Consultation:
    consultation = Consultation(farmer_id=farmer.id, **data)
    db.add(consultation)
    await db.flush()

    if settings.auto_assign_enabled:
        from app.services.expert_matching_service import find_best_expert
        expert = await find_best_expert(db, consultation)
        if expert:
            consultation.expert_id = expert.id
            consultation.auto_assigned = True

    await db.flush()
    await db.refresh(consultation)
    return consultation


async def list_consultations(db: AsyncSession, user: User, page: int = 1, page_size: int = 20) -> tuple[list[Consultation], int]:
    if user.role == UserRole.FARMER:
        condition = Consultation.farmer_id == user.id
    elif user.role == UserRole.EXPERT:
        condition = or_(Consultation.expert_id == user.id, Consultation.expert_id.is_(None))
    else:
        condition = True
    count = (await db.execute(select(func.count()).select_from(Consultation).where(condition))).scalar()
    result = await db.execute(
        select(Consultation).where(condition)
        .order_by(Consultation.priority.desc(), Consultation.created_at.desc())
        .offset((page - 1) * page_size).limit(page_size)
    )
    return list(result.scalars().all()), count


async def update_consultation_status(db: AsyncSession, consultation_id: int, user: User, status: ConsultationStatus) -> Consultation:
    result = await db.execute(select(Consultation).where(Consultation.id == consultation_id))
    consultation = result.scalar_one_or_none()
    if not consultation:
        raise NotFoundException("Consultation not found")
    if user.role == UserRole.EXPERT and consultation.expert_id is None and status == ConsultationStatus.ACCEPTED:
        consultation.expert_id = user.id
    consultation.status = status
    if status == ConsultationStatus.ACTIVE:
        consultation.started_at = datetime.now(timezone.utc)
    elif status == ConsultationStatus.COMPLETED:
        consultation.ended_at = datetime.now(timezone.utc)
        from app.services.expert_matching_service import record_consultation_metrics
        await record_consultation_metrics(db, consultation)
    await db.flush()
    await db.refresh(consultation)
    return consultation


async def add_message(db: AsyncSession, consultation_id: int, sender_id: int, content: str, msg_type: MessageType = MessageType.TEXT) -> ConsultationMessage:
    msg = ConsultationMessage(consultation_id=consultation_id, sender_id=sender_id, content=content, message_type=msg_type)
    db.add(msg)
    await db.flush()
    await db.refresh(msg)
    return msg


async def get_messages(db: AsyncSession, consultation_id: int, limit: int = 50) -> list[ConsultationMessage]:
    result = await db.execute(
        select(ConsultationMessage)
        .where(ConsultationMessage.consultation_id == consultation_id)
        .order_by(ConsultationMessage.created_at.desc())
        .limit(limit)
    )
    return list(reversed(result.scalars().all()))
