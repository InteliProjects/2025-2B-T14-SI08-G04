import os
from urllib.parse import urlparse

from dotenv import load_dotenv


load_dotenv()


def _parse_database_url(database_url: str):
	parsed = urlparse(database_url)
	username = parsed.username
	password = parsed.password
	host = parsed.hostname
	port = parsed.port
	db = (parsed.path or "").lstrip("/") or None
	return host, port, username, password, db


DATABASE_URL = os.getenv("DATABASE_URL")

CLICKHOUSE_HOST = os.getenv("CLICKHOUSE_HOST")
CLICKHOUSE_PORT = int(os.getenv("CLICKHOUSE_PORT", "8123"))
CLICKHOUSE_USER = os.getenv("CLICKHOUSE_USER")
CLICKHOUSE_PASSWORD = os.getenv("CLICKHOUSE_PASSWORD")
CLICKHOUSE_DB = os.getenv("CLICKHOUSE_DB") or os.getenv("DB_SCHEMA")

if DATABASE_URL:
	host, port, user, password, db = _parse_database_url(DATABASE_URL)
	CLICKHOUSE_HOST = CLICKHOUSE_HOST or host
	CLICKHOUSE_PORT = CLICKHOUSE_PORT or (port or 8123)
	CLICKHOUSE_USER = CLICKHOUSE_USER or user
	CLICKHOUSE_PASSWORD = CLICKHOUSE_PASSWORD or password
	CLICKHOUSE_DB = CLICKHOUSE_DB or db

# Minimal safe defaults (only if still missing)
CLICKHOUSE_HOST = CLICKHOUSE_HOST or "localhost"
CLICKHOUSE_USER = CLICKHOUSE_USER or "default"
CLICKHOUSE_DB = CLICKHOUSE_DB or "DATABASE_G04"
