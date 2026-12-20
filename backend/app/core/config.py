from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    frontend_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    database_url: str = f"sqlite:///{BASE_DIR / 'scamshield.db'}"
    max_message_chars: int = 5000
    max_upload_bytes: int = 5 * 1024 * 1024
    max_image_pixels: int = 25_000_000
    store_input_excerpt: bool = True
    tesseract_cmd: str = ""
    enable_external_reputation: bool = False
    safe_browsing_api_key: str = ""
    model_dir: Path = BASE_DIR / "app" / "ml" / "artifacts"

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.frontend_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
