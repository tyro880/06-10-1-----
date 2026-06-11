import io
import os
import uuid
import time

from PIL import Image, UnidentifiedImageError
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.diagnosis import Diagnosis, DiagnosisStatus
from app.models.fusion_inference import FusionInference
from app.models.sensor import SensorDevice, SensorReading
from app.models.user import User
from app.model_service.mock_inference import CropClassifier, MultimodalFusionClassifier
from app.core.exceptions import NotFoundException, BadRequestException

settings = get_settings()
classifier = CropClassifier()
fusion_classifier = MultimodalFusionClassifier()


def _preprocess_image(file_content: bytes) -> bytes:
    try:
        img = Image.open(io.BytesIO(file_content))
    except (UnidentifiedImageError, Exception) as e:
        raise BadRequestException(f"无法解析图片文件: {str(e)}")

    if img.mode in ("RGBA", "LA", "PA"):
        background = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "RGBA":
            background.paste(img, mask=img.split()[3])
        elif img.mode == "LA":
            rgb_img = img.convert("RGBA")
            background.paste(rgb_img, mask=rgb_img.split()[3])
        else:
            rgb_img = img.convert("RGBA")
            background.paste(rgb_img, mask=rgb_img.split()[3])
        img = background
    elif img.mode == "P":
        img = img.convert("RGBA")
        background = Image.new("RGB", img.size, (255, 255, 255))
        background.paste(img, mask=img.split()[3])
        img = background
    elif img.mode != "RGB":
        img = img.convert("RGB")

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=92)
    return buffer.getvalue()


async def _get_env_readings(db: AsyncSession, user: User, device_id: int | None = None) -> list[dict]:
    if device_id:
        device_filter = SensorDevice.id == device_id
    else:
        device_filter = (SensorDevice.user_id == user.id) | (SensorDevice.region == user.region)

    devices_result = await db.execute(
        select(SensorDevice.id).where(device_filter).limit(5)
    )
    device_ids = [row[0] for row in devices_result.all()]
    if not device_ids:
        return []

    readings_result = await db.execute(
        select(SensorReading)
        .where(SensorReading.device_id.in_(device_ids))
        .order_by(SensorReading.timestamp.desc())
        .limit(48)
    )
    readings = list(readings_result.scalars().all())
    return [
        {
            "temperature": r.temperature,
            "humidity": r.humidity,
            "soil_moisture": r.soil_moisture,
            "light_intensity": r.light_intensity,
            "wind_speed": r.wind_speed,
            "rainfall": r.rainfall,
        }
        for r in reversed(readings)
    ]


async def create_diagnosis(
    db: AsyncSession, user: User, file_content: bytes, filename: str, device_id: int | None = None
) -> Diagnosis:
    rgb_content = _preprocess_image(file_content)

    ext = ".jpg"
    stored_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(settings.upload_dir, stored_name)
    os.makedirs(settings.upload_dir, exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(rgb_content)

    diagnosis = Diagnosis(
        user_id=user.id,
        image_url=f"/uploads/{stored_name}",
        original_filename=filename,
        status=DiagnosisStatus.PROCESSING,
        sensor_device_id=device_id,
    )
    db.add(diagnosis)
    await db.flush()

    env_readings = []
    use_fusion = settings.fusion_model_enabled
    if use_fusion:
        try:
            env_readings = await _get_env_readings(db, user, device_id)
            use_fusion = len(env_readings) >= 6
        except Exception:
            use_fusion = False

    try:
        start_time = time.perf_counter()
        if use_fusion:
            result = fusion_classifier.predict(rgb_content, env_readings)
        else:
            result = classifier.predict(rgb_content)
        inference_ms = int((time.perf_counter() - start_time) * 1000)
    except Exception as e:
        diagnosis.status = DiagnosisStatus.FAILED
        await db.flush()
        raise BadRequestException(f"模型推理失败: {str(e)}")

    diagnosis.status = DiagnosisStatus.COMPLETED
    diagnosis.top1_disease = result["predictions"][0]["disease"]
    diagnosis.top1_confidence = result["predictions"][0]["confidence"]
    diagnosis.top2_disease = result["predictions"][1]["disease"]
    diagnosis.top2_confidence = result["predictions"][1]["confidence"]
    diagnosis.top3_disease = result["predictions"][2]["disease"]
    diagnosis.top3_confidence = result["predictions"][2]["confidence"]
    diagnosis.inference_time_ms = inference_ms
    diagnosis.model_version = result["model_version"]
    diagnosis.is_unknown = result.get("is_unknown", False)
    diagnosis.fusion_model_used = use_fusion

    if diagnosis.is_unknown:
        diagnosis.unknown_confidence_threshold = result.get("dynamic_threshold", settings.unknown_confidence_threshold)

    if env_readings:
        diagnosis.environmental_context = env_readings[-1] if env_readings else None

    if use_fusion and "fusion_metadata" in result:
        meta = result["fusion_metadata"]
        fusion_record = FusionInference(
            diagnosis_id=diagnosis.id,
            image_features=result.get("features"),
            env_features=meta.get("env_factors"),
            fusion_confidence=meta["fusion_confidence"],
            image_only_confidence=meta["image_only_confidence"],
            improvement_delta=meta["improvement_delta"],
            model_version=result["model_version"],
        )
        db.add(fusion_record)

    await db.flush()
    await db.refresh(diagnosis)
    return diagnosis


async def get_diagnosis(db: AsyncSession, diagnosis_id: int, user: User) -> Diagnosis:
    result = await db.execute(
        select(Diagnosis).where(Diagnosis.id == diagnosis_id, Diagnosis.user_id == user.id)
    )
    diagnosis = result.scalar_one_or_none()
    if not diagnosis:
        raise NotFoundException("Diagnosis not found")
    return diagnosis


async def get_diagnosis_history(
    db: AsyncSession, user: User, page: int = 1, page_size: int = 20
) -> tuple[list[Diagnosis], int]:
    count_result = await db.execute(
        select(func.count()).select_from(Diagnosis).where(Diagnosis.user_id == user.id)
    )
    total = count_result.scalar()
    result = await db.execute(
        select(Diagnosis)
        .where(Diagnosis.user_id == user.id)
        .order_by(Diagnosis.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = list(result.scalars().all())
    return items, total


async def submit_feedback(
    db: AsyncSession, diagnosis_id: int, user: User, is_correct: bool, correct_disease: str | None
) -> Diagnosis:
    diagnosis = await get_diagnosis(db, diagnosis_id, user)
    diagnosis.feedback_correct = is_correct
    if correct_disease:
        diagnosis.feedback_disease = correct_disease
    await db.flush()
    await db.refresh(diagnosis)
    return diagnosis
