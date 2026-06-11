import hashlib
from datetime import date

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ab_test import ABTest, ABTestResult, ABTestStatus
from app.models.diagnosis import Diagnosis
from app.core.exceptions import NotFoundException, BadRequestException


async def create_test(db: AsyncSession, data: dict) -> ABTest:
    test = ABTest(**data)
    db.add(test)
    await db.flush()
    await db.refresh(test)
    return test


async def list_tests(db: AsyncSession) -> list[ABTest]:
    result = await db.execute(select(ABTest).order_by(ABTest.created_at.desc()))
    return list(result.scalars().all())


async def update_test_status(db: AsyncSession, test_id: int, status: ABTestStatus) -> ABTest:
    result = await db.execute(select(ABTest).where(ABTest.id == test_id))
    test = result.scalar_one_or_none()
    if not test:
        raise NotFoundException("A/B test not found")
    test.status = status
    if status == ABTestStatus.RUNNING:
        test.start_date = date.today()
    elif status == ABTestStatus.COMPLETED:
        test.end_date = date.today()
    await db.flush()
    await db.refresh(test)
    return test


def assign_ab_group(user_id: int, test: ABTest) -> str:
    hash_val = int(hashlib.md5(f"{user_id}:{test.id}".encode()).hexdigest()[:8], 16)
    return "A" if (hash_val % 100) / 100.0 < test.traffic_split else "B"


async def record_result(db: AsyncSession, test_id: int, diagnosis_id: int, group: str, confidence: float) -> ABTestResult:
    ab_result = ABTestResult(test_id=test_id, diagnosis_id=diagnosis_id, group=group, confidence=confidence)
    db.add(ab_result)
    await db.flush()
    await db.refresh(ab_result)
    return ab_result


async def get_test_results(db: AsyncSession, test_id: int) -> dict:
    result = await db.execute(select(ABTest).where(ABTest.id == test_id))
    test = result.scalar_one_or_none()
    if not test:
        raise NotFoundException("A/B test not found")
    results_a = await db.execute(select(ABTestResult).where(ABTestResult.test_id == test_id, ABTestResult.group == "A"))
    results_b = await db.execute(select(ABTestResult).where(ABTestResult.test_id == test_id, ABTestResult.group == "B"))
    group_a = list(results_a.scalars().all())
    group_b = list(results_b.scalars().all())

    def calc_metrics(results):
        if not results:
            return {"count": 0, "accuracy": 0, "avg_confidence": 0}
        correct = sum(1 for r in results if r.is_correct)
        avg_conf = sum(r.confidence or 0 for r in results) / len(results)
        return {"count": len(results), "accuracy": correct / len(results) if results else 0, "avg_confidence": round(avg_conf, 4)}

    return {
        "test_id": test_id,
        "test_name": test.name,
        "status": test.status,
        "group_a": {"model_version": test.model_a_version, **calc_metrics(group_a)},
        "group_b": {"model_version": test.model_b_version, **calc_metrics(group_b)},
    }
