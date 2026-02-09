import importlib
import json
import os

import pytest


pytestmark = pytest.mark.integration


def _load_env():
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        return


def test_minio_missing_file_sad(tmp_path):
    _load_env()

    import src.extract.minio_ingestor

    print("\n[Sad 1/4] Testing missing file download...")
    endpoint = os.getenv("MINIO_ENDPOINT")
    if not endpoint:
        pytest.skip("MINIO_ENDPOINT missing")

    ingestor = src.extract.minio_ingestor.MinioIngestor(
        endpoint=endpoint,
        access_key=os.getenv("MINIO_ACCESS_KEY"),
        secret_key=os.getenv("MINIO_SECRET_KEY"),
        bucket_name="data",
        base_folder="TEST_ERROR",
        output_dir=str(tmp_path),
        secure=False,
        max_retries=1,
    )

    result = ingestor._download_object("GHOST_FILE.pdf")
    assert result is None


def test_pdf_corrupted_file_sad(tmp_path):
    _load_env()

    import src.transform.pdf_to_text

    print("\n[Sad 2/4] Testing corrupted PDF...")
    bad_pdf = tmp_path / "corrupt.pdf"
    bad_pdf.write_text("GARBAGE_NOT_PDF", encoding="utf-8")

    extractor = src.transform.pdf_to_text.PdfTextExtractor(ocr_lang="eng")
    result = extractor.process_pdf(str(bad_pdf), "TEST")

    assert result.extraction_mode == "failed"
    assert result.error is not None


def test_llm_invalid_key_sad(tmp_path):
    _load_env()

    import src.transform.llm_extractor

    print("\n[Sad 3/4] Testing invalid LLM API Key...")
    if os.getenv("RUN_LLM_NEGATIVE_TESTS", "").strip().lower() not in {"1", "true", "yes", "y", "on"}:
        pytest.skip("Set RUN_LLM_NEGATIVE_TESTS=1 to run negative LLM integration.")
    if not os.getenv("LLM_MODEL"):
        pytest.skip("Missing LLM_MODEL.")
    original_key = os.environ.get("LLM_API_KEY")

    try:
        os.environ["LLM_API_KEY"] = "INVALID_KEY_123"
        importlib.reload(src.transform.llm_extractor)

        folder = tmp_path / "CADESP"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "doc.txt").write_text("Test Content", encoding="utf-8")
        os.environ["DOWNLOAD_OUTPUT_DIR"] = str(tmp_path)

        try:
            src.transform.llm_extractor.llm_extract_from_txt(txt_dir=tmp_path)
        except Exception:
            return

        json_file = src.transform.llm_extractor.JSON_OUTPUT_FILE
        if json_file.exists():
            data = json.loads(json_file.read_text(encoding="utf-8"))
            has_data = any(i.get("source_file") == "doc.txt" for i in data.get("data", []))
            assert not has_data, "Should not extract data with invalid key"

    finally:
        if original_key is not None:
            os.environ["LLM_API_KEY"] = original_key
        else:
            os.environ.pop("LLM_API_KEY", None)
        importlib.reload(src.transform.llm_extractor)


def test_warehouse_db_connection_fail_sad(tmp_path):
    _load_env()

    import src.load.warehouse_etl
    import src.load.warehouse_models

    print("\n[Sad 4/4] Testing invalid DB connection...")
    if os.getenv("RUN_DB_NEGATIVE_TESTS", "").strip().lower() not in {"1", "true", "yes", "y", "on"}:
        pytest.skip("Set RUN_DB_NEGATIVE_TESTS=1 to run negative DB integration.")
    original_url = os.environ.get("DATABASE_URL")

    try:
        os.environ["DATABASE_URL"] = "clickhouse+native://user:pass@localhost:9999/db"

        importlib.reload(src.load.warehouse_models)
        importlib.reload(src.load.warehouse_etl)

        json_file = tmp_path / "fake.json"
        payload = {"data": [{"document_type": "CADESP", "source_file": "t.pdf"}]}
        json_file.write_text(json.dumps(payload), encoding="utf-8")

        with pytest.raises(Exception):
            src.load.warehouse_etl.load_data_from_json(json_file)

    finally:
        if original_url is not None:
            os.environ["DATABASE_URL"] = original_url
        else:
            os.environ.pop("DATABASE_URL", None)
        importlib.reload(src.load.warehouse_models)
        importlib.reload(src.load.warehouse_etl)
