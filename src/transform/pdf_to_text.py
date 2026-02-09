import os
import logging
from dataclasses import dataclass
from typing import List, Optional, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed

import fitz
from pdf2image import convert_from_path
import pytesseract

# ============================================================
# 1. LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("pdf_text_pipeline")


# ============================================================
# 2. DATA CLASSES
# ============================================================

@dataclass
class PdfProcessingResult:
    """Result returned after processing a single PDF into text."""
    original_path: str
    txt_path: Optional[str]
    document_type: str
    is_scanned: bool
    pages: int
    ocr_pages: int
    extraction_mode: str
    error: Optional[str] = None


# ============================================================
# 3. UTIL: ENCONTRAR PDFs POR DIRETÓRIO
# ============================================================

def find_pdf_files(base_dir: str) -> Dict[str, List[str]]:
    """Scan a directory tree and group PDFs by document type.

    The document type is inferred as the folder name immediately above the PDF.

    Examples:
        ../data/CADESP/file1.pdf -> document_type="CADESP"
        ../data/CTM/sub/x.pdf    -> document_type="CTM" (parent folder is "sub")

    Args:
        base_dir: Root directory to scan.

    Returns:
        A mapping of document_type -> list of PDF paths.
    """
    pdf_files: Dict[str, List[str]] = {}
    for root, _, files in os.walk(base_dir):
        for file in files:
            if file.lower().endswith(".pdf"):
                # document_type = pasta imediatamente acima
                parent_dir = os.path.basename(root)
                document_type = parent_dir or "UNKNOWN"

                full_path = os.path.join(root, file)
                pdf_files.setdefault(document_type, []).append(full_path)

    return pdf_files

# ============================================================
# 4. CLASSE PRINCIPAL
# ============================================================

class PdfTextExtractor:
    """Extract text from PDFs using native extraction and OCR when needed.

    Responsibilities:
        - Extract native text via PyMuPDF.
        - Decide whether OCR is needed based on heuristics.
        - Apply OCR (pdf2image + pytesseract) when needed.
        - Save a `.txt` next to each PDF.
        - Support parallel processing.
    """

    def __init__(
        self,
        ocr_lang: str = "por",
        ocr_dpi: int = 300,
        min_chars_threshold: int = 200,
        min_text_pages_ratio: float = 0.3,
        garbage_chars_ratio: float = 0.5,
        max_workers: int = 4,
    ):
        """Create a PDF text extractor.

        Args:
            ocr_lang: OCR language passed to pytesseract.
            ocr_dpi: Render DPI used by pdf2image.
            min_chars_threshold: Minimum number of extracted characters to consider native text usable.
            min_text_pages_ratio: Minimum ratio of pages with dense text.
            garbage_chars_ratio: Threshold ratio for considering the extracted text as garbled.
            max_workers: Max worker threads for parallel processing.
        """
        self.ocr_lang = ocr_lang
        self.ocr_dpi = ocr_dpi
        self.min_chars_threshold = min_chars_threshold
        self.min_text_pages_ratio = min_text_pages_ratio
        self.garbage_chars_ratio = garbage_chars_ratio
        self.max_workers = max_workers

    # -------------------------------
    # Extração nativa via PyMuPDF
    # -------------------------------
    def _extract_text_native(self, file_path: str) -> tuple[str, int, int]:
        """Extract text using PyMuPDF.

        Args:
            file_path: Path to the PDF file.

        Returns:
            A tuple (full_text, total_pages, dense_text_pages).
        """
        text_chunks: List[str] = []
        text_pages = 0
        total_pages = 0

        with fitz.open(file_path) as doc:
            total_pages = len(doc)
            for page in doc:
                page_text = page.get_text("text")  # modo 'text' é mais estruturado
                if page_text and len(page_text.strip()) > 50:
                    text_pages += 1
                text_chunks.append(page_text or "")

        full_text = "\n".join(text_chunks)
        return full_text, total_pages, text_pages

    # -------------------------------
    # Extração via OCR
    # -------------------------------
    def _extract_text_ocr(self, file_path: str) -> tuple[str, int]:
        """Run OCR on all pages of a PDF.

        Args:
            file_path: Path to the PDF file.

        Returns:
            A tuple (full_text, total_ocr_pages).
        """
        logger.info(f"[OCR] Iniciando OCR em: {file_path}")
        images = convert_from_path(file_path, dpi=self.ocr_dpi)
        ocr_text_chunks: List[str] = []

        for img in images:
            ocr_text = pytesseract.image_to_string(img, lang=self.ocr_lang)
            ocr_text_chunks.append(ocr_text)

        full_ocr_text = "\n".join(ocr_text_chunks)
        return full_ocr_text, len(images)

    # -------------------------------
    # Decisão: o texto é lixo?
    # -------------------------------
    def _is_text_garbled(self, text: str) -> bool:
        """Heuristic to detect garbled extracted text.

        Criteria:
            1) Ratio of non-printable / Unicode replacement characters.
            2) Ratio of characters outside common letters/numbers/punctuation.

        Args:
            text: Extracted text.

        Returns:
            True if text is likely garbled, otherwise False.
        """
        import string
        import re

        if not text or not text.strip():
            return False

        clean_text = text.strip()
        text_len = len(clean_text)
        if text_len == 0:
            return False

        # --- CRITÉRIO 1: Caracteres não imprimíveis ---
        REPLACEMENT_CHAR = "\ufffd"
        non_printable_count = 0
        for char in clean_text:
            if char not in string.printable or char == REPLACEMENT_CHAR:
                non_printable_count += 1
        
        non_printable_ratio = non_printable_count / text_len
        if non_printable_ratio > self.garbage_chars_ratio:
            logger.info(
                f"[DECISION] Texto parece lixo (proporção de não imprimíveis: {non_printable_ratio:.2f}). "
                f"Considerando PDF escaneado."
            )
            return True

        # --- CRITÉRIO 2: Caracteres que não são palavras/números ---
        # Remove espaços, pontuação, letras e números. O que sobra é "lixo".
        non_alphanum_text = re.sub(r"[\s\w.,!?;:()\[\]'\"-]", "", clean_text)
        non_alphanum_ratio = len(non_alphanum_text) / text_len
        
        # Usamos um threshold um pouco mais baixo para este critério
        if non_alphanum_ratio > self.garbage_chars_ratio * 0.8: # Ex: 0.4 se o principal for 0.5
            logger.info(
                f"[DECISION] Texto parece lixo (proporção de não alfanuméricos: {non_alphanum_ratio:.2f}). "
                f"Considerando PDF escaneado."
            )
            return True

        return False

    # -------------------------------
    # Decisão: é escaneado ou não?
    # -------------------------------
    def _should_use_ocr(
        self,
        native_text: str,
        total_pages: int,
        text_pages: int,
    ) -> bool:
        """Decide whether OCR should be used for a PDF.

        OCR is used when:
            - native text is garbled, or
            - total native characters < min_chars_threshold, or
            - dense-text pages ratio < min_text_pages_ratio.

        Args:
            native_text: Text extracted natively.
            total_pages: Total number of pages in the PDF.
            text_pages: Number of pages with dense native text.

        Returns:
            True if OCR should be used, otherwise False.
        """
        if self._is_text_garbled(native_text):
            return True
        
        total_chars = len(native_text.strip())
        if total_chars < self.min_chars_threshold:
            logger.info(
                f"[DECISION] Texto nativo muito curto ({total_chars} chars). "
                f"Considerando PDF escaneado."
            )
            return True

        if total_pages > 0:
            ratio = text_pages / total_pages
            if ratio < self.min_text_pages_ratio:
                logger.info(
                    f"[DECISION] Poucas páginas com texto denso "
                    f"({text_pages}/{total_pages} -> {ratio:.2f}). "
                    f"Considerando PDF escaneado."
                )
                return True

        return False

    # -------------------------------
    # Processar um único PDF
    # -------------------------------
    def process_pdf(self, file_path: str, document_type: str) -> PdfProcessingResult:
        logger.info(f"[PDF] Processando: {file_path} (doc_type={document_type})")

        txt_output_path = os.path.splitext(file_path)[0] + ".txt"

        try:
            # 1) Extração nativa
            native_text, total_pages, text_pages = self._extract_text_native(file_path)
            
            use_ocr = self._should_use_ocr(
                native_text=native_text,
                total_pages=total_pages,
                text_pages=text_pages,
            )

            is_scanned = False
            extraction_mode = "native"

            final_text = native_text
            ocr_pages = 0

            # 2) Se for escaneado, faz OCR
            if use_ocr:
                is_scanned = True
                extraction_mode = "ocr"
                final_text, ocr_pages = self._extract_text_ocr(file_path)

                # fallback: se o OCR por algum motivo também resultar em pouco texto,
                # ainda mantemos o texto nativo, mas marcamos como fraco.
                if len(final_text.strip()) < self.min_chars_threshold:
                    extraction_mode = "native+ocr_fallback"
                    final_text = native_text + "\n\n" + final_text

            # 3) Salvar TXT
            os.makedirs(os.path.dirname(txt_output_path), exist_ok=True)
            with open(txt_output_path, "w", encoding="utf-8") as f:
                if not final_text.strip():
                    f.write("[EXTRACTION FAILED: NO TEXT FOUND]")
                else:
                    f.write(final_text)

            logger.info(
                f"[OK] PDF processado: {file_path} -> {txt_output_path} "
                f"(mode={extraction_mode}, scanned={is_scanned})"
            )

            return PdfProcessingResult(
                original_path=file_path,
                txt_path=txt_output_path,
                document_type=document_type,
                is_scanned=is_scanned,
                pages=total_pages,
                ocr_pages=ocr_pages,
                extraction_mode=extraction_mode,
            )

        except Exception as e:
            logger.error(f"[ERROR] Falha ao processar PDF {file_path}: {e}", exc_info=True)
            return PdfProcessingResult(
                original_path=file_path,
                txt_path=None,
                document_type=document_type,
                is_scanned=False,
                pages=0,
                ocr_pages=0,
                extraction_mode="failed",
                error=str(e),
            )
        
    def process_spreadsheet(self, file_path: str, document_type: str):
        logger.info(f"[SPREADSHEET] Processando: {file_path} (doc_type={document_type})")
        

    # -------------------------------
    # Processar todos os PDFs do diretório base
    # -------------------------------
    def process_all_pdfs(self, base_dir: str) -> List[PdfProcessingResult]:
        """Process all PDFs under a base directory in parallel.

        Args:
            base_dir: Directory to search for PDFs.

        Returns:
            A list of per-file processing results.
        """
        logger.info(f"[START] Procurando PDFs em: {base_dir}")
        pdf_files_by_type = find_pdf_files(base_dir)

        total_pdf_files = sum(len(files) for files in pdf_files_by_type.values())
        logger.info(f"[INFO] PDFs encontrados: {total_pdf_files}")

        pdf_results: List[PdfProcessingResult] = []

        # Processar PDFs em paralelo
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = []
            for doc_type, files in pdf_files_by_type.items():
                for file_path in files:
                    futures.append(
                        executor.submit(self.process_pdf, file_path, doc_type)
                    )

            completed = 0
            for future in as_completed(futures):
                result = future.result()
                pdf_results.append(result)
                completed += 1
                if completed % 10 == 0 or completed == total_pdf_files:
                    logger.info(f"[PROGRESS] {completed}/{total_pdf_files} PDFs processados")

        logger.info("[END] Processamento de PDFs concluído.")
        return pdf_results
    
        # Processar Spreadsheets em paralelo
        # with ThreadPoolExecutor(max_workers=self.max_workers) as executor:


# ============================================================
# 5. FUNÇÃO DE ALTO NÍVEL (para main.py)
# ============================================================

def run_pdf_text() -> List[PdfProcessingResult]:
    """Run the PDF-to-text step (native extraction + OCR).

    Reads the base directory from environment variables and processes all PDFs.

    Returns:
        A list of processing results.
    """
    base_data_path = os.getenv("DOWNLOAD_OUTPUT_DIR", "../data")

    extractor = PdfTextExtractor(
        ocr_lang=os.getenv("OCR_LANG", "por"),
        ocr_dpi=int(os.getenv("OCR_DPI", "300")),
        min_chars_threshold=int(os.getenv("PDF_MIN_CHARS", "200")),
        min_text_pages_ratio=float(os.getenv("PDF_MIN_TEXT_RATIO", "0.3")),
        garbage_chars_ratio=float(os.getenv("PDF_GARBAGE_RATIO", 0.5)),
        max_workers=int(os.getenv("PDF_MAX_WORKERS", "4")),
    )

    results = extractor.process_all_pdfs(base_data_path)

    summary = {
        "total": len(results),
        "processed_ok": sum(1 for r in results if r.extraction_mode != "failed"),
        "failed": sum(1 for r in results if r.extraction_mode == "failed"),
        "scanned": sum(1 for r in results if r.is_scanned),
    }
    logger.info(f"[SUMMARY] {summary}")

    return results


# Mantém a possibilidade de rodar diretamente esse módulo
def main():
    run_pdf_text()


if __name__ == "__main__":
    main()  # pragma: no cover
