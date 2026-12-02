from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    app_name: str = "RoadSafe Analytics API"
    app_version: str = "1.0.0"
    debug: bool = False
    database_url: str = "postgresql+psycopg2://akbarhusain@127.0.0.1:5432/roadsafe_analytics"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    max_upload_mb: int = 50
    ml_artifacts_dir: str = "artifacts/ml_models"
    sample_dataset_path: str = "data/sample_uk_dft_collisions_2023.csv"

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def ml_artifacts_path(self) -> Path:
        path = Path(self.ml_artifacts_dir)
        return path if path.is_absolute() else BASE_DIR / path

    @property
    def sample_csv_path(self) -> Path:
        path = Path(self.sample_dataset_path)
        return path if path.is_absolute() else BASE_DIR / path


@lru_cache
def get_settings() -> Settings:
    return Settings()
