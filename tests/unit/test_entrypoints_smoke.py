import importlib


def test_main_py_main_calls_run_full_pipeline(monkeypatch):
    import src.main as main

    called = {"ok": False}

    monkeypatch.setattr(main, "run_full_pipeline", lambda: called.__setitem__("ok", True))
    main.main()

    assert called["ok"] is True


def test_minio_ingestor_main_calls_run(monkeypatch):
    import src.extract.minio_ingestor as mi

    called = {"ok": False}

    monkeypatch.setattr(mi, "run_minio_ingestion", lambda: called.__setitem__("ok", True))
    mi.main()

    assert called["ok"] is True


def test_warehouse_views_run_init_views_calls_create_views(monkeypatch):
    import src.load.warehouse_views as views

    called = {"ok": False}

    monkeypatch.setattr(views, "create_views", lambda: called.__setitem__("ok", True))
    views.run_init_views()

    assert called["ok"] is True


def test_pdf_to_text_main_calls_run(monkeypatch):
    import src.transform.pdf_to_text as pdf_to_text

    called = {"ok": False}

    monkeypatch.setattr(pdf_to_text, "run_pdf_text", lambda: called.__setitem__("ok", True))
    pdf_to_text.main()

    assert called["ok"] is True


def test_llm_extractor_main_calls_run(monkeypatch):
    import src.transform.llm_extractor as llm

    called = {"ok": False}

    monkeypatch.setattr(llm, "run_llm_extraction", lambda: called.__setitem__("ok", True))
    llm.main()

    assert called["ok"] is True


def test_warehouse_etl_main_calls_run(monkeypatch):
    import src.load.warehouse_etl as etl

    called = {"ok": False}

    monkeypatch.setattr(etl, "run_load_from_json", lambda: called.__setitem__("ok", True))
    etl.main()

    assert called["ok"] is True
