import json
import os

import pytest


pytestmark = pytest.mark.integration


def _load_env():
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        # Integração pode rodar mesmo sem python-dotenv
        return


def test_minio_connection_real(tmp_path):
    _load_env()

    from src.extract.minio_ingestor import MinioIngestor

    print("\n[1/4] Testing MinIO...")
    endpoint = os.getenv("MINIO_ENDPOINT")
    access = os.getenv("MINIO_ACCESS_KEY")
    secret = os.getenv("MINIO_SECRET_KEY")
    secure = os.getenv("MINIO_SECURE", "false").strip().lower() in {"1", "true", "yes", "y", "on"}

    if not endpoint or not access or not secret:
        pytest.skip("Missing MINIO_ENDPOINT/MINIO_ACCESS_KEY/MINIO_SECRET_KEY.")

    ingestor = MinioIngestor(
        endpoint=endpoint,
        access_key=access,
        secret_key=secret,
        bucket_name="data",
        base_folder="CONNECTION_TEST",
        output_dir=str(tmp_path),
        secure=secure,
    )

    try:
        ingestor.client.list_buckets()
    except Exception as e:
        pytest.fail(f"MinIO connection failure ({endpoint}): {e}")


def test_pdf_extraction_real_file(tmp_path):
    _load_env()

    import fitz

    from src.transform.pdf_to_text import PdfTextExtractor

    print("\n[2/4] Testing PDF/OCR...")

    pdf_path = tmp_path / "docker_test.pdf"

    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), "Test Integration Docker G04. " * 5, fontsize=12)
    doc.save(str(pdf_path))
    doc.close()

    extractor = PdfTextExtractor(
        ocr_lang="eng",
        min_chars_threshold=1,
        min_text_pages_ratio=0.0,
        garbage_chars_ratio=1.0,
    )

    result = extractor.process_pdf(str(pdf_path), "TEST")

    assert result.extraction_mode == "native"
    assert os.path.exists(result.txt_path)

    with open(result.txt_path, "r", encoding="utf-8") as f:
        text_content = f.read()
        assert "Test Integration" in text_content


def test_llm_extraction_real_api(tmp_path):
    _load_env()

    from src.transform.llm_extractor import llm_extract_from_txt

    print("\n[3/4] Testing LLM...")
    if not os.getenv("LLM_API_KEY"):
        pytest.skip("Missing LLM_API_KEY.")
    if not os.getenv("LLM_MODEL"):
        pytest.skip("Missing LLM_MODEL.")

    doc_type_folder = tmp_path / "CADESP"
    doc_type_folder.mkdir(parents=True, exist_ok=True)

    txt_file = doc_type_folder / "doc_test.txt"
    txt_file.write_text(
        "CNPJ: 12.345.678/0001-90\nRazão Social: DOCKER TEST COMPANY",
        encoding="utf-8",
    )

    os.environ["DOWNLOAD_OUTPUT_DIR"] = str(tmp_path)

    # Avoid writing into repo output during integration
    import src.transform.llm_extractor as llm
    llm.JSON_OUTPUT_FILE = tmp_path / "llm_out.json"

    try:
        llm_extract_from_txt(txt_dir=tmp_path)
    except Exception as e:
        pytest.fail(f"LLM API Error: {e}")
