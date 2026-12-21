"""A Vercel preview never starts with production database secrets (DEPLOYMENT.md, SECURITY.md)."""

from typing import Any

import pytest
from pydantic import ValidationError

from app.core.config import Settings

SECRET = "sb_secret_x"  # noqa: S105 (a fake value for the test)
PROD_DB = "postgresql://postgres.ref:pw@aws-0-ap-northeast-1.pooler.supabase.com:6543/postgres"


def make(**kw: Any) -> Settings:
    return Settings(_env_file=None, **kw)


def test_production_may_hold_secrets() -> None:
    make(vercel_env="production", database_url=PROD_DB, supabase_secret_key=SECRET)


def test_preview_without_secrets_starts() -> None:
    make(vercel_env="preview")


@pytest.mark.parametrize("kw", [{"database_url": PROD_DB}, {"supabase_secret_key": SECRET}])
def test_preview_with_secrets_refuses_to_start(kw: dict[str, str]) -> None:
    with pytest.raises(ValidationError, match="PREVIEW_DATABASE_IS_TEST"):
        make(vercel_env="preview", **kw)


def test_preview_with_a_marked_test_database_starts() -> None:
    make(vercel_env="preview", database_url=PROD_DB, preview_database_is_test=True)
