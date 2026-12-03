from fastapi import APIRouter
from pydantic import BaseModel

from app.service.kaggle_service import is_kaggle_available
from app.settings import get_settings

router = APIRouter(prefix="/api/config", tags=["config"])
settings = get_settings()


class FeaturesConfig(BaseModel):
    flink_enabled: bool
    kaggle_enabled: bool
    ml_profiler_enabled: bool
    stats_enabled: bool


class AppConfig(BaseModel):
    auth_required: bool
    google_client_id: str
    features: FeaturesConfig


@router.get("")
def get_app_config() -> AppConfig:
    return AppConfig(
        auth_required=settings.is_environment_production(),
        google_client_id=settings.google_client_id,
        features=FeaturesConfig(
            flink_enabled=settings.is_flink_enabled,
            kaggle_enabled=is_kaggle_available(),
            ml_profiler_enabled=settings.is_ml_profiler_enabled,
            stats_enabled=settings.stats_enabled,
        ),
    )
