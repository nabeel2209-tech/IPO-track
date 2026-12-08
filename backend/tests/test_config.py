import pytest
from pydantic import ValidationError

from app.config import Settings, normalize_database_url


@pytest.mark.parametrize(
    "given, expected",
    [
        ("postgres://u:p@host:5432/db", "postgresql+psycopg://u:p@host:5432/db"),
        ("postgresql://u:p@host/db?sslmode=require", "postgresql+psycopg://u:p@host/db?sslmode=require"),
        ("postgresql+psycopg://u:p@host/db", "postgresql+psycopg://u:p@host/db"),
        ("  postgresql://u:p@host/db\n", "postgresql+psycopg://u:p@host/db"),  # pasted with stray whitespace
        ("sqlite://", "sqlite://"),
        ("sqlite:////tmp/ipo.db", "sqlite:////tmp/ipo.db"),
    ],
)
def test_database_url_is_pointed_at_psycopg3(given, expected):
    assert normalize_database_url(given) == expected


def test_empty_database_url_gives_a_clear_error(monkeypatch):
    # What GitHub Actions passes when the DATABASE_URL secret doesn't exist.
    monkeypatch.setenv("DATABASE_URL", "")
    with pytest.raises(ValidationError, match="DATABASE_URL is set but empty"):
        Settings(_env_file=None)


def test_unset_database_url_falls_back_to_sqlite(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert Settings(_env_file=None).database_url.startswith("sqlite:///")
