from pathlib import Path

import fitz

from src.transform.pdf_to_text import find_pdf_files, PdfTextExtractor


def _make_pdf(path: Path, text: str):
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), text, fontsize=12)
    doc.save(str(path))
    doc.close()


def test_find_pdf_files_groups_by_parent_folder(tmp_path):
    cadesp_dir = tmp_path / "CADESP"
    cadesp_dir.mkdir(parents=True, exist_ok=True)
    pdf1 = cadesp_dir / "a.pdf"
    _make_pdf(pdf1, "x" * 300)

    result = find_pdf_files(str(tmp_path))
    assert "CADESP" in result
    assert any(Path(p).name == "a.pdf" for p in result["CADESP"])


def test_process_all_pdfs_runs(tmp_path):
    cadesp_dir = tmp_path / "CADESP"
    cadesp_dir.mkdir(parents=True, exist_ok=True)
    pdf1 = cadesp_dir / "a.pdf"
    pdf2 = cadesp_dir / "b.pdf"
    _make_pdf(pdf1, "Hello" * 100)
    _make_pdf(pdf2, "World" * 100)

    extractor = PdfTextExtractor(min_chars_threshold=1, min_text_pages_ratio=0.0, max_workers=1)
    results = extractor.process_all_pdfs(str(tmp_path))

    assert len(results) == 2
    assert all(r.extraction_mode == "native" for r in results)
    assert (cadesp_dir / "a.txt").exists()
    assert (cadesp_dir / "b.txt").exists()
