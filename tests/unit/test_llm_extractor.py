import json
import importlib
from pathlib import Path

import src.transform.llm_extractor as llm_extractor


def test_clean_llm_json_response_strips_code_fences():
    raw = """```json\n{\"a\": 1}\n```"""
    assert llm_extractor.clean_llm_json_response(raw) == {"a": 1}


def test_clean_llm_json_response_returns_none_on_invalid_json():
    raw = "```json\n{not json}\n```"
    assert llm_extractor.clean_llm_json_response(raw) is None


def test_llm_extract_from_txt_writes_cache(tmp_path, monkeypatch):
    # Recarrega para garantir que usamos paths isolados
    importlib.reload(llm_extractor)

    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps({"plan": [{"document_type": "CADESP"}]}), encoding="utf-8")

    prompt_path = tmp_path / "prompt.md"
    prompt_path.write_text("<<DOCUMENT_TEXT_CHUNK>>\n<<FIELDS_TO_EXTRACT_JSON>>", encoding="utf-8")

    out_path = tmp_path / "data.json"

    monkeypatch.setattr(llm_extractor, "EXTRACTION_PLAN_PATH", plan_path)
    monkeypatch.setattr(llm_extractor, "EXTRACTOR_PROMPT_PATH", prompt_path)
    monkeypatch.setattr(llm_extractor, "JSON_OUTPUT_FILE", out_path)

    # Evita qualquer chamada à API e dependência de google.generativeai
    monkeypatch.setattr(llm_extractor, "call_llm_api", lambda prompt, max_retries=3: "{\"cnpj\": \"1\"}")

    # cria estrutura de txt
    base = tmp_path / "CADESP"
    base.mkdir(parents=True, exist_ok=True)
    (base / "doc1.txt").write_text("CNPJ: 1", encoding="utf-8")

    llm_extractor.llm_extract_from_txt(txt_dir=Path(tmp_path))

    saved = json.loads(out_path.read_text(encoding="utf-8"))
    assert "processed_files" in saved
    assert "data" in saved
    assert "doc1.txt" in saved["processed_files"]
    assert any(item.get("source_file") == "doc1.txt" for item in saved["data"])
