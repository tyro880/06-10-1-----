from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.disease import Disease
from app.core.exceptions import NotFoundException


async def list_diseases(
    db: AsyncSession, category: str | None = None, page: int = 1, page_size: int = 20
) -> tuple[list[Disease], int]:
    query = select(Disease)
    count_query = select(func.count()).select_from(Disease)
    if category:
        query = query.where(Disease.category == category)
        count_query = count_query.where(Disease.category == category)
    total = (await db.execute(count_query)).scalar()
    result = await db.execute(query.order_by(Disease.name).offset((page - 1) * page_size).limit(page_size))
    return list(result.scalars().all()), total


async def get_disease(db: AsyncSession, disease_id: int) -> Disease:
    result = await db.execute(select(Disease).where(Disease.id == disease_id))
    disease = result.scalar_one_or_none()
    if not disease:
        raise NotFoundException("Disease not found")
    return disease


async def search_diseases(db: AsyncSession, keyword: str, page: int = 1, page_size: int = 20) -> tuple[list[Disease], int]:
    pattern = f"%{keyword}%"
    condition = or_(
        Disease.name.ilike(pattern),
        Disease.symptoms.ilike(pattern),
        Disease.affected_crops.ilike(pattern),
    )
    count_query = select(func.count()).select_from(Disease).where(condition)
    total = (await db.execute(count_query)).scalar()
    result = await db.execute(
        select(Disease).where(condition).order_by(Disease.name).offset((page - 1) * page_size).limit(page_size)
    )
    return list(result.scalars().all()), total


async def create_disease(db: AsyncSession, data: dict) -> Disease:
    disease = Disease(**data)
    db.add(disease)
    await db.flush()
    await db.refresh(disease)
    return disease
