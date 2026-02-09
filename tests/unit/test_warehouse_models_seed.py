import json

import src.load.warehouse_models as warehouse_models


class _DocType:
    def __init__(self, name):
        self.name = name


class _Query:
    def __init__(self, existing):
        self._existing = existing

    def all(self):
        return [_DocType(n) for n in self._existing]


class _Session:
    def __init__(self, existing):
        self._existing = set(existing)
        self.added = []
        self.committed = 0

    def query(self, model):
        return _Query(self._existing)

    def add(self, obj):
        self.added.append(obj)

    def commit(self):
        self.committed += 1


def test_uuid_str_is_uuid_like():
    val = warehouse_models.uuid_str()
    assert isinstance(val, str)
    assert len(val) == 36
    assert val.count("-") == 4


def test_seed_document_types_adds_missing(monkeypatch):
    plan = {
        "plan": [
            {"document_type": "CADESP", "target_table": "t", "file_format": "pdf"},
            {"document_type": "CRC", "target_table": "t2", "file_format": "pdf"},
        ]
    }
    monkeypatch.setattr(warehouse_models, "EXTRACTION_PLAN", plan)

    session = _Session(existing={"CADESP"})

    warehouse_models.seed_document_types(session)

    # Só deve adicionar CRC
    assert len(session.added) == 1
    assert session.committed == 1

    added = session.added[0]
    assert getattr(added, "name") == "CRC"
    schema_json = json.loads(getattr(added, "schema_json"))
    assert schema_json["file_format"] == "pdf"
