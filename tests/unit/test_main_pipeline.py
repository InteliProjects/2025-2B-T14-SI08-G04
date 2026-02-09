from unittest.mock import Mock

import src.main


def test_run_full_pipeline_calls_steps_in_order(monkeypatch):
    calls = []

    monkeypatch.setattr(src.main, "run_minio_ingestion", Mock(side_effect=lambda: calls.append("extract")))
    monkeypatch.setattr(src.main, "run_pdf_text", Mock(side_effect=lambda: calls.append("pdf")))
    monkeypatch.setattr(src.main, "run_llm_extraction", Mock(side_effect=lambda: calls.append("llm")))
    monkeypatch.setattr(src.main, "run_init_db", Mock(side_effect=lambda: calls.append("init_db")))
    monkeypatch.setattr(src.main, "run_init_views", Mock(side_effect=lambda: calls.append("views")))
    monkeypatch.setattr(src.main, "run_load_from_json", Mock(side_effect=lambda: calls.append("load")))

    src.main.run_full_pipeline()

    assert calls == ["extract", "pdf", "llm", "init_db", "views", "load"]
