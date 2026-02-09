import json

import src.transform.llm_extractor as llm_extractor


def test_load_cache_creates_empty_when_missing(tmp_path, monkeypatch):
    out = tmp_path / "data.json"
    monkeypatch.setattr(llm_extractor, "JSON_OUTPUT_FILE", out)

    cache = llm_extractor.load_cache()
    assert cache == {"processed_files": [], "data": []}


def test_save_cache_roundtrip(tmp_path, monkeypatch):
    out = tmp_path / "data.json"
    monkeypatch.setattr(llm_extractor, "JSON_OUTPUT_FILE", out)

    data = {"processed_files": ["a.txt"], "data": [{"x": 1}]}
    llm_extractor.save_cache(data)

    loaded = json.loads(out.read_text(encoding="utf-8"))
    assert loaded["processed_files"] == ["a.txt"]
    assert loaded["data"][0]["x"] == 1


def test_infer_document_type_from_path_uses_mapping():
    assert llm_extractor.infer_document_type_from_path("/any/CADESP") == "CADESP"
