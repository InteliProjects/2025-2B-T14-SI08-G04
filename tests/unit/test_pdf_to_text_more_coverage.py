import os

import pytest

from src.transform.pdf_to_text import PdfTextExtractor, PdfProcessingResult, run_pdf_text


def test_is_text_garbled_detects_non_printable_replacement_char():
    extractor = PdfTextExtractor(garbage_chars_ratio=0.1)
    assert extractor._is_text_garbled("\ufffd\ufffd\ufffd\ufffd\ufffdABC") is True


def test_is_text_garbled_detects_non_alphanum_ratio():
    extractor = PdfTextExtractor(garbage_chars_ratio=0.5)
    # '@' is not part of the allowed punctuation set in the regex -> should be considered "lixo"
    assert extractor._is_text_garbled("@@@@@@@@@@") is True


def test_process_pdf_native_plus_ocr_fallback_writes_combined_text(tmp_path, monkeypatch):
    extractor = PdfTextExtractor(min_chars_threshold=50)

    pdf_path = tmp_path / "x.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n%fake\n")

    monkeypatch.setattr(extractor, "_extract_text_native", lambda fp: ("NATIVE" * 20, 1, 1))
    monkeypatch.setattr(extractor, "_should_use_ocr", lambda **kwargs: True)
    monkeypatch.setattr(extractor, "_extract_text_ocr", lambda fp: ("tiny", 1))

    result = extractor.process_pdf(str(pdf_path), "TEST")

    assert result.extraction_mode == "native+ocr_fallback"
    assert result.txt_path is not None
    txt = (tmp_path / "x.txt").read_text(encoding="utf-8")
    assert "NATIVE" in txt
    assert "tiny" in txt


def test_process_pdf_writes_failed_placeholder_when_no_text(tmp_path, monkeypatch):
    extractor = PdfTextExtractor(min_chars_threshold=1)

    pdf_path = tmp_path / "y.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n%fake\n")

    monkeypatch.setattr(extractor, "_extract_text_native", lambda fp: ("", 1, 0))
    monkeypatch.setattr(extractor, "_should_use_ocr", lambda **kwargs: False)

    result = extractor.process_pdf(str(pdf_path), "TEST")
    assert result.extraction_mode == "native"

    txt = (tmp_path / "y.txt").read_text(encoding="utf-8")
    assert "[EXTRACTION FAILED: NO TEXT FOUND]" in txt


def test_process_pdf_returns_failed_result_on_exception(tmp_path, monkeypatch):
    extractor = PdfTextExtractor()

    pdf_path = tmp_path / "z.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n%fake\n")

    def boom(_):
        raise RuntimeError("bad")

    monkeypatch.setattr(extractor, "_extract_text_native", boom)

    result = extractor.process_pdf(str(pdf_path), "TEST")
    assert result.extraction_mode == "failed"
    assert result.error == "bad"


def test_process_spreadsheet_smoke():
    extractor = PdfTextExtractor()
    assert extractor.process_spreadsheet("a.xlsx", "TEST") is None


def test_process_all_pdfs_progress_every_10(monkeypatch):
    extractor = PdfTextExtractor(max_workers=2)

    fake_paths = [f"/tmp/f{i}.pdf" for i in range(10)]

    import src.transform.pdf_to_text as mod

    monkeypatch.setattr(mod, "find_pdf_files", lambda base_dir: {"CADESP": fake_paths})

    def fake_process_pdf(file_path: str, document_type: str):
        return PdfProcessingResult(
            original_path=file_path,
            txt_path=None,
            document_type=document_type,
            is_scanned=False,
            pages=1,
            ocr_pages=0,
            extraction_mode="native",
        )

    monkeypatch.setattr(extractor, "process_pdf", fake_process_pdf)

    results = extractor.process_all_pdfs("/any")
    assert len(results) == 10


def test_run_pdf_text_reads_env_and_returns_results(monkeypatch):
    monkeypatch.setenv("DOWNLOAD_OUTPUT_DIR", "/data")
    monkeypatch.setenv("OCR_LANG", "por")
    monkeypatch.setenv("OCR_DPI", "200")
    monkeypatch.setenv("PDF_MIN_CHARS", "123")
    monkeypatch.setenv("PDF_MIN_TEXT_RATIO", "0.2")
    monkeypatch.setenv("PDF_GARBAGE_RATIO", "0.4")
    monkeypatch.setenv("PDF_MAX_WORKERS", "2")

    # Patch process_all_pdfs to avoid any real filesystem/ocr activity
    def fake_process_all(_self, base_dir: str):
        assert base_dir == "/data"
        return [
            PdfProcessingResult("a.pdf", "a.txt", "T", True, 1, 1, "ocr"),
            PdfProcessingResult("b.pdf", None, "T", False, 0, 0, "failed", error="x"),
        ]

    monkeypatch.setattr(PdfTextExtractor, "process_all_pdfs", fake_process_all)

    results = run_pdf_text()
    assert len(results) == 2
    assert any(r.extraction_mode == "failed" for r in results)
