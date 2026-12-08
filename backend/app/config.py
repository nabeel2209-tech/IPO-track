"""Application settings, read from environment variables (or a .env file)."""

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_DIR / "data"

# Neon, Supabase and Heroku hand out postgres:// or postgresql:// URLs, which SQLAlchemy maps to
# psycopg2. Only psycopg 3 is installed, so point those at it.
_POSTGRES_SCHEMES = ("postgres://", "postgresql://")


def normalize_database_url(url: str) -> str:
    url = url.strip()
    if not url:
        raise ValueError("DATABASE_URL is set but empty. Unset it to use the local SQLite file, or set it to a postgresql+psycopg://user:password@host:5432/dbname URL.")
    for scheme in _POSTGRES_SCHEMES:
        if url.startswith(scheme):
            return "postgresql+psycopg://" + url[len(scheme) :]
    return url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # SQLite by default so the project runs with zero setup; set a Postgres URL in production.
    database_url: str = f"sqlite:///{DATA_DIR / 'ipo.db'}"

    # Comma-separated list of origins allowed to call the API from a browser.
    cors_origins: str = "http://localhost:5173"

    # AI question answering (optional). Without a key the /api/ask endpoint returns 503.
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-haiku-5-5"
    ask_max_question_chars: int = 300
    ask_per_ip_per_day: int = 15
    ask_global_per_day: int = 300

    @field_validator("database_url")
    @classmethod
    def _check_database_url(cls, v: str) -> str:
        return normalize_database_url(v)

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
