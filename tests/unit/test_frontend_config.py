import importlib

import src.frontend.config as config


def test_parse_database_url_splits_components():
    host, port, user, password, db = config._parse_database_url(
        "clickhouse+http://default:pass@localhost:8123/DATABASE_G04"
    )
    assert host == "localhost"
    assert port == 8123
    assert user == "default"
    assert password == "pass"
    assert db == "DATABASE_G04"


def test_env_overrides_are_applied(monkeypatch):
    # Evita que load_dotenv() recarregue DB_SCHEMA do arquivo .env durante o reload
    import dotenv

    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: None)

    monkeypatch.setenv("DATABASE_URL", "clickhouse+http://u:p@dbhost:8123/DB1")
    monkeypatch.delenv("CLICKHOUSE_HOST", raising=False)
    monkeypatch.delenv("CLICKHOUSE_USER", raising=False)
    monkeypatch.delenv("CLICKHOUSE_PASSWORD", raising=False)
    monkeypatch.delenv("CLICKHOUSE_DB", raising=False)
    monkeypatch.delenv("DB_SCHEMA", raising=False)

    importlib.reload(config)

    assert config.CLICKHOUSE_HOST == "dbhost"
    assert config.CLICKHOUSE_USER == "u"
    assert config.CLICKHOUSE_PASSWORD == "p"
    assert config.CLICKHOUSE_DB == "DB1"


def test_defaults_when_database_url_missing(monkeypatch):
    import dotenv

    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: None)

    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("CLICKHOUSE_HOST", raising=False)
    monkeypatch.delenv("CLICKHOUSE_USER", raising=False)
    monkeypatch.delenv("CLICKHOUSE_DB", raising=False)
    monkeypatch.delenv("DB_SCHEMA", raising=False)

    importlib.reload(config)

    assert config.CLICKHOUSE_HOST == "localhost"
    assert config.CLICKHOUSE_USER == "default"
    assert config.CLICKHOUSE_DB == "DATABASE_G04"


def test_database_url_does_not_override_existing_host(monkeypatch):
    import dotenv

    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: None)

    monkeypatch.setenv("DATABASE_URL", "clickhouse+http://u:p@dbhost:8123/DB1")
    monkeypatch.setenv("CLICKHOUSE_HOST", "already-set")
    monkeypatch.delenv("CLICKHOUSE_USER", raising=False)
    monkeypatch.delenv("CLICKHOUSE_PASSWORD", raising=False)
    monkeypatch.delenv("CLICKHOUSE_DB", raising=False)
    monkeypatch.delenv("DB_SCHEMA", raising=False)

    importlib.reload(config)

    assert config.CLICKHOUSE_HOST == "already-set"
