import json
import os
import sys
import types
from pathlib import Path

import pytest

import src.transform.llm_extractor as llm_extractor


def test_require_llm_config_raises_when_missing(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)

    with pytest.raises(RuntimeError):
        llm_extractor._require_llm_config()


def test_get_llm_client_uses_fake_google_module_and_caches(monkeypatch):
    # Reset global cache
    monkeypatch.setattr(llm_extractor, "_llm_client", None)
    monkeypatch.setattr(llm_extractor, "_llm_client_config", None)

    monkeypatch.setenv("LLM_API_KEY", "k")
    monkeypatch.setenv("LLM_MODEL", "m1")

    calls = {"configure": 0, "model": []}

    fake_genai = types.ModuleType("google.generativeai")

    def configure(api_key: str):
        assert api_key == "k"
        calls["configure"] += 1

    class GenerativeModel:
        def __init__(self, model: str):
            calls["model"].append(model)
            self.model = model

    fake_genai.configure = configure
    fake_genai.GenerativeModel = GenerativeModel

    # Provide both the parent package and the submodule for import to work
    google_pkg = types.ModuleType("google")
    monkeypatch.setitem(sys.modules, "google", google_pkg)
    monkeypatch.setitem(sys.modules, "google.generativeai", fake_genai)

    c1 = llm_extractor._get_llm_client()
    c2 = llm_extractor._get_llm_client()
    assert c1 is c2
    assert calls["configure"] == 1
    assert calls["model"] == ["m1"]

    # Change config -> new client instance
    monkeypatch.setenv("LLM_MODEL", "m2")
    c3 = llm_extractor._get_llm_client()
    assert c3 is not c1
    assert calls["configure"] == 2
    assert calls["model"] == ["m1", "m2"]


def test_call_llm_api_retries_then_succeeds(monkeypatch):
    class ResponseNoText:
        pass

    class ResponseWithText:
        text = "ok"

    attempts = {"n": 0}

    class FakeClient:
        def generate_content(self, prompt, generation_config=None):
            attempts["n"] += 1
            if attempts["n"] == 1:
                raise RuntimeError("boom")
            if attempts["n"] == 2:
                return ResponseNoText()
            return ResponseWithText()

    monkeypatch.setattr(llm_extractor, "_get_llm_client", lambda: FakeClient())

    out = llm_extractor.call_llm_api("p", max_retries=3)
    assert out == "ok"
    assert attempts["n"] == 3


def test_call_llm_api_returns_none_after_all_failures(monkeypatch):
    class FakeClient:
        def generate_content(self, prompt, generation_config=None):
            raise RuntimeError("nope")

    monkeypatch.setattr(llm_extractor, "_get_llm_client", lambda: FakeClient())
    assert llm_extractor.call_llm_api("p", max_retries=2) is None


def test_load_cache_recreates_when_invalid_json(tmp_path, monkeypatch):
    out = tmp_path / "data.json"
    out.write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(llm_extractor, "JSON_OUTPUT_FILE", out)

    cache = llm_extractor.load_cache()
    assert cache == {"processed_files": [], "data": []}


def test_llm_extract_from_txt_covers_branching(tmp_path, monkeypatch):
    # Ensure config passes without real secrets.
    monkeypatch.setenv("LLM_API_KEY", "k")
    monkeypatch.setenv("LLM_MODEL", "m")

    plan_path = tmp_path / "plan.json"
    plan_path.write_text(
        json.dumps({"plan": [{"document_type": "CADESP", "fields": ["x"]}]}),
        encoding="utf-8",
    )

    prompt_path = tmp_path / "prompt.md"
    prompt_path.write_text("TXT=<<DOCUMENT_TEXT_CHUNK>>\nPLAN=<<FIELDS_TO_EXTRACT_JSON>>", encoding="utf-8")

    out_path = tmp_path / "out.json"

    monkeypatch.setattr(llm_extractor, "EXTRACTION_PLAN_PATH", plan_path)
    monkeypatch.setattr(llm_extractor, "EXTRACTOR_PROMPT_PATH", prompt_path)
    monkeypatch.setattr(llm_extractor, "JSON_OUTPUT_FILE", out_path)

    # Files:
    # - CADESP/a.txt: valid list payload with non-dict item
    # - CADESP/b.txt: raw empty -> skip
    # - UNKNOWN/c.txt: no plan -> skip
    base_cadesp = tmp_path / "CADESP"
    base_cadesp.mkdir()
    a = base_cadesp / "a.txt"
    b = base_cadesp / "b.txt"
    a.write_text("A_CONTENT", encoding="utf-8")
    b.write_text("B_CONTENT", encoding="utf-8")

    base_unknown = tmp_path / "UNKNOWN"
    base_unknown.mkdir()
    (base_unknown / "c.txt").write_text("hello", encoding="utf-8")

    def fake_call(prompt: str, max_retries: int = 3):
        if "A_CONTENT" in prompt:
            return "[{\"cnpj\": \"1\"}, 123]"
        if "B_CONTENT" in prompt:
            return ""
        return "{bad json"

    monkeypatch.setattr(llm_extractor, "call_llm_api", fake_call)

    # Run once
    llm_extractor.llm_extract_from_txt(txt_dir=tmp_path)

    saved = json.loads(out_path.read_text(encoding="utf-8"))
    assert "a.txt" in saved["processed_files"]
    assert "b.txt" not in saved["processed_files"]
    assert all(isinstance(item, dict) for item in saved["data"])

    # Run twice to cover "already processed" skip
    llm_extractor.llm_extract_from_txt(txt_dir=tmp_path)

    saved2 = json.loads(out_path.read_text(encoding="utf-8"))
    assert saved2["processed_files"].count("a.txt") == 1
