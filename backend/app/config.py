from functools import lru_cache
import json
import os
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
ENV_FILE = PROJECT_ROOT / ".env"


class Settings(BaseModel):
    """Application configuration loaded from environment variables."""

    model_config = ConfigDict(extra="ignore")

    app_name: str = "Sankalpa"
    app_version: str = "0.1.0"
    app_description: str = "AI productivity planning platform."
    environment: str = "development"
    debug: bool = False

    api_v1_prefix: str = "/api/v1"

    database_url: str = f"sqlite:///{BASE_DIR / 'sankalpa.db'}"

    cors_origins: list[str] = Field(default_factory=list)

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> list[str]:
        """Accept CORS origins as a JSON array or comma-separated string."""

        if value is None or value == "":
            return []

        if isinstance(value, list):
            return value

        if isinstance(value, str):
            value = value.strip()
            if value.startswith("["):
                return list(json.loads(value))
            return [origin.strip() for origin in value.split(",") if origin.strip()]

        raise TypeError("cors_origins must be a list or string")


def read_env_file(path: Path) -> dict[str, str]:
    """Read simple KEY=VALUE pairs from a .env file."""

    if not path.exists():
        return {}

    values: dict[str, str] = {}

    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()

        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue

        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")

    return values


def build_settings_values() -> dict[str, Any]:
    """Merge .env values and real environment variables."""

    env_values = read_env_file(ENV_FILE)
    raw_values = {**env_values, **os.environ}

    def value_for(*names: str, default: Any) -> Any:
        for name in names:
            if name in raw_values:
                return raw_values[name]
        return default

    return {
        "app_name": value_for(
            "SANKALPA_APP_NAME",
            "APP_NAME",
            default=Settings.model_fields["app_name"].default,
        ),
        "app_version": value_for(
            "SANKALPA_APP_VERSION",
            "APP_VERSION",
            default=Settings.model_fields["app_version"].default,
        ),
        "app_description": value_for(
            "SANKALPA_APP_DESCRIPTION",
            "APP_DESCRIPTION",
            default=Settings.model_fields["app_description"].default,
        ),
        "environment": value_for(
            "SANKALPA_ENVIRONMENT",
            "ENVIRONMENT",
            default=Settings.model_fields["environment"].default,
        ),
        "debug": value_for(
            "SANKALPA_DEBUG",
            "APP_DEBUG",
            default=Settings.model_fields["debug"].default,
        ),
        "api_v1_prefix": value_for(
            "SANKALPA_API_V1_PREFIX",
            "API_V1_PREFIX",
            default=Settings.model_fields["api_v1_prefix"].default,
        ),
        "database_url": value_for(
            "SANKALPA_DATABASE_URL",
            "DATABASE_URL",
            default=Settings.model_fields["database_url"].default,
        ),
        "cors_origins": value_for(
            "SANKALPA_CORS_ORIGINS",
            "CORS_ORIGINS",
            default=[],
        ),
    }


@lru_cache
def get_settings() -> Settings:
    """Return cached settings so configuration is parsed only once."""

    return Settings(**build_settings_values())


settings = get_settings()
