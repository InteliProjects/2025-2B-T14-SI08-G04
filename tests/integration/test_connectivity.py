import os
import re

import pytest


pytestmark = pytest.mark.integration


def _load_env() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        return


def _bool_env(name: str, default: str = "false") -> bool:
    value = os.getenv(name, default).strip().lower()
    return value in {"1", "true", "yes", "y", "on"}


def _require_env(*names: str) -> None:
    missing = [n for n in names if not os.getenv(n)]
    if missing:
        pytest.skip(f"Missing env vars for integration: {', '.join(missing)}")


def _make_test_db_url(url: str) -> str:
    # Replace the trailing database name segment with a test db.
    # Works for: clickhouse+http://user:pass@host:8123/DBNAME
    m = re.match(r"^(.*?)/([^/?#]+)([?#].*)?$", url)
    if not m:
        return url

    prefix, _db, suffix = m.group(1), m.group(2), m.group(3) or ""
    return f"{prefix}/DATABASE_G04_TEST{suffix}"


def _normalize_clickhouse_url(url: str) -> str:
    # Keep this aligned with src/load/warehouse_models.py behavior.
    if "clickhouse+native" in url:
        url = url.replace("clickhouse+native", "clickhouse+http")
        url = url.replace(":9000", ":8123")
    return url


def test_minio_connectivity():
    _load_env()
    _require_env("MINIO_ENDPOINT", "MINIO_ACCESS_KEY", "MINIO_SECRET_KEY")

    from minio import Minio

    endpoint = os.getenv("MINIO_ENDPOINT")
    access = os.getenv("MINIO_ACCESS_KEY")
    secret = os.getenv("MINIO_SECRET_KEY")
    secure = _bool_env("MINIO_SECURE", "false")

    client = Minio(endpoint, access_key=access, secret_key=secret, secure=secure)

    # Small but real API call; validates auth + reachability.
    buckets = client.list_buckets()
    assert isinstance(buckets, list)


def test_clickhouse_connectivity_select_1():
    _load_env()
    _require_env("DATABASE_URL")

    from sqlalchemy import create_engine, text

    database_url = _normalize_clickhouse_url(os.getenv("DATABASE_URL"))

    # If someone points to native, this repo rewrites to http at runtime;
    # here we just use whatever DATABASE_URL is set to.
    engine = create_engine(database_url)

    with engine.connect() as conn:
        value = conn.execute(text("SELECT 1")).scalar()

    assert int(value) == 1


def test_clickhouse_init_and_insert_isolated_db(tmp_path, monkeypatch):
    _load_env()
    _require_env("DATABASE_URL")

    # Use an isolated test database/schema to avoid destructive operations
    # (init_db drops tables).
    base_url = os.getenv("DATABASE_URL")
    test_url = _make_test_db_url(base_url)

    monkeypatch.setenv("DATABASE_URL", test_url)
    monkeypatch.setenv("DB_SCHEMA", "DATABASE_G04_TEST")

    import importlib
    import src.load.warehouse_models as models
    import src.load.warehouse_etl as etl

    importlib.reload(models)
    importlib.reload(etl)

    # Create schema and tables in the isolated test db.
    models.init_db()

    # Minimal payload that should be accepted.
    json_file = tmp_path / "payload.json"
    json_file.write_text(
        '{"data": [{"document_type": "CADESP", "source_file": "integration.pdf", "cnpj": "00.000.000/0001-00", "razao_social": "INTEGRATION TEST", "data_emissao": "2025-01-01"}]}',
        encoding="utf-8",
    )

    etl.load_data_from_json(json_file)
