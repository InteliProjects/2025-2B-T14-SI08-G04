import json
from pathlib import Path

import pytest

import src.load.warehouse_etl as warehouse_etl


class _Obj:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class _Query:
    def __init__(self, session, model):
        self._session = session
        self._model = model
        self._filters = {}

    def filter_by(self, **kwargs):
        self._filters.update(kwargs)
        return self

    def first(self):
        return self._session._first(self._model, self._filters)

    def all(self):
        return self._session._all(self._model)


class _FakeSession:
    def __init__(self):
        self.added = []
        self._clients_by_cnpj = {}
        self._files_by_name = {}
        self._times_by_date = {}
        self._doc_types = [
            _Obj(id="DT1", name="CADESP  \x00"),
        ]
        self._facts = set()
        self._commits = 0
        self._rolled_back = False
        self._closed = False

    def query(self, model):
        # O SQLAlchemy permite session.query(FactDocument.id). Aqui, no fake,
        # tratamos isso como uma query de FactDocument.
        if model == FactDocument.id:
            model = FactDocument
        return _Query(self, model)

    def add(self, obj):
        self.added.append(obj)

    def flush(self):
        # no-op (ids já gerados nos objetos fake)
        return None

    def commit(self):
        self._commits += 1

    def rollback(self):
        self._rolled_back = True

    def close(self):
        self._closed = True

    # ---- query resolvers ----
    def _all(self, model):
        if model.__name__ == "DimDocumentType":
            return self._doc_types
        return []

    def _first(self, model, filters):
        name = model.__name__
        if name == "DimClient":
            cnpj = filters.get("cnpj")
            return self._clients_by_cnpj.get(cnpj)

        if name == "DimFile":
            filename = filters.get("filename")
            return self._files_by_name.get(filename)

        if name == "DimTime":
            date = filters.get("date")
            return self._times_by_date.get(date)

        if name == "FactDocument":
            key = (filters.get("file_id"), filters.get("document_type_id"))
            if key in self._facts:
                return _Obj(id="FACT1")
            return None

        return None


class DimClient:
    __name__ = "DimClient"

    def __init__(self, cnpj, razao_social, created_at):
        self.id = f"C_{cnpj}"
        self.cnpj = cnpj
        self.razao_social = razao_social
        self.created_at = created_at


class DimFile:
    __name__ = "DimFile"

    def __init__(self, filename, source, file_type, ingested_at):
        self.id = f"F_{filename}"
        self.filename = filename


class DimTime:
    __name__ = "DimTime"

    def __init__(self, date, year, month, day, quarter, day_of_week, month_name):
        self.id = f"T_{date.isoformat()}"
        self.date = date


class DimDocumentType:
    __name__ = "DimDocumentType"


class FactDocument:
    __name__ = "FactDocument"

    # usado para session.query(FactDocument.id)
    id = "id"

    def __init__(
        self,
        client_id,
        document_type_id,
        time_id,
        file_id,
        data_value,
        status,
        raw_identifier,
    ):
        self.id = "FACT_NEW"
        self.client_id = client_id
        self.document_type_id = document_type_id
        self.time_id = time_id
        self.file_id = file_id
        self.data_value = data_value
        self.status = status
        self.raw_identifier = raw_identifier


def test_load_data_from_json_offline(tmp_path, monkeypatch):
    # Substitui modelos e SessionLocal por fakes
    fake_session = _FakeSession()

    def _session_factory():
        return fake_session

    monkeypatch.setattr(warehouse_etl, "SessionLocal", _session_factory)

    monkeypatch.setattr(warehouse_etl, "DimClient", DimClient)
    monkeypatch.setattr(warehouse_etl, "DimFile", DimFile)
    monkeypatch.setattr(warehouse_etl, "DimTime", DimTime)
    monkeypatch.setattr(warehouse_etl, "DimDocumentType", DimDocumentType)
    monkeypatch.setattr(warehouse_etl, "FactDocument", FactDocument)

    # Instrumenta get_or_create_* para preencher stores do FakeSession
    original_get_or_create_file = warehouse_etl.get_or_create_file

    def _get_or_create_file(session, filename, source="Upload"):
        file_id = original_get_or_create_file(session, filename, source)
        # criar e registrar
        obj = _Obj(id=file_id, filename=filename)
        session._files_by_name[filename] = obj
        return file_id

    monkeypatch.setattr(warehouse_etl, "get_or_create_file", _get_or_create_file)

    original_get_or_create_client = warehouse_etl.get_or_create_client

    def _get_or_create_client(session, raw_data):
        client_id = original_get_or_create_client(session, raw_data)
        if client_id:
            # raw_data pode conter cnpj
            normalized = {warehouse_etl.clean_key(k): v for k, v in raw_data.items()}
            cnpj = (
                normalized.get("cnpj")
                or normalized.get("cpf")
                or normalized.get("cnpj_emitente")
                or normalized.get("cnpj_destinatario")
            )
            if cnpj:
                session._clients_by_cnpj[cnpj] = _Obj(id=client_id, cnpj=cnpj)
        return client_id

    monkeypatch.setattr(warehouse_etl, "get_or_create_client", _get_or_create_client)

    original_get_or_create_time = warehouse_etl.get_or_create_time

    def _get_or_create_time(session, date_obj):
        time_id = original_get_or_create_time(session, date_obj)
        if time_id and date_obj:
            session._times_by_date[date_obj] = _Obj(id=time_id, date=date_obj)
        return time_id

    monkeypatch.setattr(warehouse_etl, "get_or_create_time", _get_or_create_time)

    # Payload com: 1 registro válido, 1 doc_type inexistente, 1 duplicado
    json_path = tmp_path / "data.json"
    payload = {
        "data": [
            {
                "document_type": "CADESP",
                "source_file": "a.pdf",
                "cnpj": "11",
                "razao_social": "ACME",
                "data_emissao": "01/12/2025",
                "numero_certidao": "X",
            },
            {
                "document_type": "UNKNOWN",
                "source_file": "b.pdf",
            },
            {
                "document_type": "CADESP",
                "source_file": "a.pdf",
                "cnpj": "11",
                "data_emissao": "01/12/2025",
            },
        ]
    }
    json_path.write_text(json.dumps(payload), encoding="utf-8")

    # Marca o segundo como duplicado depois da primeira inserção
    def _add_fact_side_effect(obj):
        fake_session.added.append(obj)
        if getattr(obj, "file_id", None) and getattr(obj, "document_type_id", None):
            fake_session._facts.add((obj.file_id, obj.document_type_id))

    monkeypatch.setattr(fake_session, "add", _add_fact_side_effect)

    warehouse_etl.load_data_from_json(Path(json_path))

    # Deve ter commitado e fechado
    assert fake_session._closed is True
    assert fake_session._commits >= 1

    # Um fato criado (o duplicado deve ser skip)
    facts = [x for x in fake_session.added if isinstance(x, FactDocument)]
    assert len(facts) == 1


def test_load_data_from_json_missing_file_does_not_raise(tmp_path, monkeypatch):
    fake_session = _FakeSession()
    monkeypatch.setattr(warehouse_etl, "SessionLocal", lambda: fake_session)

    # Não deve levantar exceção
    warehouse_etl.load_data_from_json(tmp_path / "missing.json")
    assert fake_session._closed is True


def test_get_or_create_client_returns_none_without_identifier():
    session = _FakeSession()
    assert warehouse_etl.get_or_create_client(session, {"nome": "X"}) is None
