from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/crop_diagnosis"
    sync_database_url: str = "postgresql://postgres:postgres@localhost:5432/crop_diagnosis"
    secret_key: str = "dev-secret-key-not-for-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    upload_dir: str = "./uploads"
    max_image_size: int = 10 * 1024 * 1024
    triton_url: str = "localhost:8001"
    triton_model_repository: str = "./triton-models"
    redis_url: str = "redis://localhost:6379/0"
    use_mock_model: bool = True

    # Phase 1: Unknown detection
    unknown_confidence_threshold: float = 0.35

    # Phase 2: Multimodal fusion
    fusion_model_enabled: bool = True
    fusion_improvement_threshold: float = 0.05

    # Phase 3: Consultation
    auto_assign_enabled: bool = True
    consultation_sla_minutes: int = 120

    # Phase 4: Drift monitoring
    drift_check_enabled: bool = True
    drift_check_interval_hours: int = 24
    auto_retrain_enabled: bool = False
    retrain_min_samples: int = 500
    model_validation_improvement_threshold: float = 0.01

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
