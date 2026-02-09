import src.load.warehouse_views as warehouse_views


class _Conn:
    def __init__(self):
        self.sql = []

    def execute(self, stmt):
        # stmt pode ser sqlalchemy.text(...) ou string
        self.sql.append(str(stmt))


class _BeginCtx:
    def __init__(self, conn):
        self._conn = conn

    def __enter__(self):
        return self._conn

    def __exit__(self, exc_type, exc, tb):
        return False


class _Engine:
    def __init__(self, conn):
        self._conn = conn

    def begin(self):
        return _BeginCtx(self._conn)


def test_create_views_emits_sql(monkeypatch):
    conn = _Conn()
    engine = _Engine(conn)

    monkeypatch.setattr(warehouse_views, "engine", engine)
    monkeypatch.setattr(warehouse_views, "DB_SCHEMA", "DATABASE_G04")

    warehouse_views.create_views()

    joined = "\n".join(conn.sql)
    assert "CREATE VIEW IF NOT EXISTS DATABASE_G04.vw_dim_client" in joined
    assert "CREATE VIEW IF NOT EXISTS DATABASE_G04.vw_documents_enriched" in joined
