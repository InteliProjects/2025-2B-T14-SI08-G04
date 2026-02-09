import fitz

from src.transform.pdf_to_text import PdfTextExtractor


def _make_pdf_with_text(path, text: str):
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), text, fontsize=12)
    doc.save(str(path))
    doc.close()


def test_should_use_ocr_when_native_text_too_short():
    extractor = PdfTextExtractor(min_chars_threshold=200, min_text_pages_ratio=0.3, garbage_chars_ratio=0.5)
    assert extractor._should_use_ocr(native_text="x", total_pages=1, text_pages=1) is True


def test_process_pdf_native_writes_txt(tmp_path):
    pdf_path = tmp_path / "a.pdf"
    _make_pdf_with_text(pdf_path, "Hello World" * 20)

    extractor = PdfTextExtractor(min_chars_threshold=1, min_text_pages_ratio=0.0, garbage_chars_ratio=1.0)
    result = extractor.process_pdf(str(pdf_path), "TEST")

    assert result.extraction_mode == "native"
    assert result.txt_path is not None

    txt = (tmp_path / "a.txt").read_text(encoding="utf-8")
    assert "Hello World" in txt


def test_process_pdf_ocr_path_uses_mocked_ocr(tmp_path, monkeypatch):
    pdf_path = tmp_path / "b.pdf"
    _make_pdf_with_text(pdf_path, "tiny")

    extractor = PdfTextExtractor(min_chars_threshold=200, min_text_pages_ratio=1.0)

    # Força OCR sem chamar pdf2image/pytesseract reais
    monkeypatch.setattr(extractor, "_extract_text_native", lambda fp: ("", 1, 0))
    monkeypatch.setattr(extractor, "_extract_text_ocr", lambda fp: ("X" * 300, 1))

    result = extractor.process_pdf(str(pdf_path), "TEST")

    assert result.extraction_mode == "ocr"
    assert (tmp_path / "b.txt").read_text(encoding="utf-8").strip() == ("X" * 300)
