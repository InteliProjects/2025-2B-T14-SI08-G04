"""
Módulo TRANSFORM do pipeline ETL.
Aqui unificamos:

1) PdfTextExtractor  (extração nativa + OCR)
2) Funções utilitárias de PDF
3) Pipeline de extração via LLM
4) Funções de cache, prompts e plano de extração
"""

# ============================================================
# IMPORTS GLOBAIS
# ============================================================

import os
import json
import logging
import datetime
from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from concurrent.futures import ThreadPoolExecutor, as_completed

import fitz  # PyMuPDF
from pdf2image import convert_from_path
import pytesseract
import requests
import openai
from dotenv import load_dotenv

load_dotenv()


# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("transform_module")


# ============================================================
# --------------------  PARTE 1 ------------------------------
#       PDF PROCESSING + OCR ENGINE  (SEU PRIMEIRO ARQUIVO)
# ============================================================

@dataclass
class PdfProcessingResult:
    original_path: str
    txt_path: Optional[str]
    document_type: str
    is_scanned: bool
    pages: int
    ocr_pages: int
    extraction_mode: str
    error: Optional[str] = None


def find_pdf_files(base_dir: str) -> Dict[str, List[str]]:
    pdf_files = {}
    for root, _, files in os.walk(base_dir):
        for file in files:
            if file.lower().endswith(".pdf"):
                parent_dir = os.path.basename(root)
                doc_type = parent_dir or "UNKNOWN"
                full_path = os.path.join(root, file)
                pdf_files.setdefault(doc_type, []).append(full_path)
    return pdf_files


class PdfTextExtractor:
    def __init__(
        self,
        ocr_lang="por",
        ocr_dpi=300,
        min_chars_threshold=200,
        min_text_pages_ratio=0.3,
        garbage_chars_ratio=0.5,
        max_workers=4,
    ):
        self.ocr_lang = ocr_lang
        self.ocr_dpi = ocr_dpi
        self.min_chars_threshold = min_chars_threshold
        self.min_text_pages_ratio = min_text_pages_ratio
        self.garbage_chars_ratio = garbage_chars_ratio
        self.max_workers = max_workers

    # ----------- NATIVE EXTRACTION -----------
    def _extract_text_native(self, file_path):
        text_chunks = []
        text_pages = 0

        with fitz.open(file_path) as doc:
            total_pages = len(doc)
            for page in doc:
                txt = page.get_text("text")
                if txt and len(txt.strip()) > 50:
                    text_pages += 1
                text_chunks.append(txt or "")

        return "\n".join(text_chunks), total_pages, text_pages

    # ----------- OCR EXTRACTION -----------
    def _extract_text_ocr(self, file_path):
        images = convert_from_path(file_path, dpi=self.ocr_dpi)
        ocr_text_chunks = []

        for img in images:
            text = pytesseract.image_to_string(img, lang=self.ocr_lang)
            ocr_text_chunks.append(text)

        return "\n".join(ocr_text_chunks), len(images)

    # ----------- TEXT GARBLED CHECK -----------
    def _is_text_garbled(self, text: str) -> bool:
        import string, re

        if not text.strip():
            return False

        clean = text.strip()
        length = len(clean)
        REPLACEMENT = "\ufffd"

        non_printable = sum(
            1 for c in clean if c not in string.printable or c == REPLACEMENT
        )

        if non_printable / length > self.garbage_chars_ratio:
            return True

        non_alphanum = re.sub(r"[\s\w.,!?;:()\[\]'\"-]", "", clean)
        return len(non_alphanum) / length > self.garbage_chars_ratio * 0.8

    # ----------- SHOULD USE OCR? -----------
    def _should_use_ocr(self, native_text, total_pages, text_pages):
        if self._is_text_garbled(native_text):
            return True

        if len(native_text.strip()) < self.min_chars_threshold:
            return True

        if total_pages > 0:
            if text_pages / total_pages < self.min_text_pages_ratio:
                return True

        return False

    # ----------- PROCESS SINGLE PDF -----------
    def process_pdf(self, file_path, document_type):
        txt_path = os.path.splitext(file_path)[0] + ".txt"

        try:
            native_text, total_pages, text_pages = self._extract_text_native(file_path)

            use_ocr = self._should_use_ocr(native_text, total_pages, text_pages)

            if use_ocr:
                final_text, ocr_pages = self._extract_text_ocr(file_path)
                is_scanned = True
                extraction_mode = "ocr"
            else:
                final_text = native_text
                ocr_pages = 0
                is_scanned = False
                extraction_mode = "native"

            os.makedirs(os.path.dirname(txt_path), exist_ok=True)
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(final_text or "[NO TEXT FOUND]")

            return PdfProcessingResult(
                original_path=file_path,
                txt_path=txt_path,
                document_type=document_type,
                is_scanned=is_scanned,
                pages=total_pages,
                ocr_pages=ocr_pages,
                extraction_mode=extraction_mode,
            )

        except Exception as e:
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

    # ----------- PROCESS ALL PDFs -----------
    def process_all_pdfs(self, base_dir):
        pdfs = find_pdf_files(base_dir)
        results = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
            futures = []
            for doc_type, files in pdfs.items():
                for f in files:
                    futures.append(ex.submit(self.process_pdf, f, doc_type))

            for fut in as_completed(futures):
                results.append(fut.result())

        return results


# ============================================================
# --------------------  PARTE 2 ------------------------------
#         LLM EXTRACTION PIPELINE (SEU SEGUNDO ARQUIVO)
# ============================================================

EXTRACTION_PLAN_PATH = os.path.join(os.getcwd(), "plan.json")
EXTRACTOR_PROMPT_PATH = os.path.join(os.getcwd(), "prompts", "extractor_prompt_granular.md")
JSON_OUTPUT_FILE = os.path.join(os.getcwd(), "../json_extractor_output", "data.json")

LLM_ENDPOINT = os.getenv("LLM_ENDPOINT", "http://10.8.8.10:11500/api/generate")
LLM_MODEL = os.getenv("LLM_MODEL", "gemma3n:latest")

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
OPENAI_MODEL = "gpt-4o-mini"


def call_llm_api(prompt: str, timeout=120, max_retries=3):
    payload = {
        "model": LLM_MODEL,
        "prompt": prompt,
        "stream": False,
    }
    headers = {"Content-Type": "application/json"}

    for attempt in range(max_retries):
        try:
            r = requests.post(LLM_ENDPOINT, json=payload, headers=headers, timeout=timeout)
            if r.status_code == 200:
                data = r.json()
                return data.get("response")
        except:
            continue
    return None


def load_extraction_plan():
    with open(EXTRACTION_PLAN_PATH, "r", encoding="utf-8") as f:
        d = json.load(f)
    return {item["document_type"]: item for item in d.get("plan", [])}


def load_extractor_prompt():
    with open(EXTRACTOR_PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()


def load_cache():
    if not os.path.exists(JSON_OUTPUT_FILE):
        return {"processed_files": [], "data": []}
    try:
        with open(JSON_OUTPUT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {"processed_files": [], "data": []}


def save_cache(data):
    os.makedirs(os.path.dirname(JSON_OUTPUT_FILE), exist_ok=True)
    tmp = JSON_OUTPUT_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    os.replace(tmp, JSON_OUTPUT_FILE)


def clean_llm_json_response(text):
    if not text:
        return None
    t = text.strip()
    if t.startswith("```json"):
        t = t[len("```json"):].strip()
        if t.endswith("```"):
            t = t[:-3].strip()
    try:
        return json.loads(t)
    except:
        return None


def infer_document_type_from_path(root: str):
    return os.path.basename(root)


def data_extraction(data_files_path: str):
    plan = load_extraction_plan()
    prompt_template = load_extractor_prompt()
    cache = load_cache()
    processed = set(cache.get("processed_files", []))

    for root, _, files in os.walk(data_files_path):
        for file in files:
            if not file.lower().endswith(".txt"):
                continue

            if file in processed:
                continue

            txt_path = os.path.join(root, file)
            with open(txt_path, "r", encoding="utf-8") as f:
                content = f.read()

            doc_type = infer_document_type_from_path(root)
            plan_for_doc = plan.get(doc_type)
            if not plan_for_doc:
                continue

            final_prompt = (
                prompt_template
                .replace("<<DOCUMENT_TEXT_CHUNK>>", content)
                .replace("<<FIELDS_TO_EXTRACT_JSON>>", json.dumps(plan_for_doc, ensure_ascii=False))
            )

            raw = call_llm_api(final_prompt)
            parsed = clean_llm_json_response(raw)
            ts = datetime.datetime.now().isoformat()

            if isinstance(parsed, dict):
                parsed["source_file"] = file
                parsed["document_type"] = doc_type
                parsed["timestamp"] = ts
                cache["data"].append(parsed)

            elif isinstance(parsed, list):
                for item in parsed:
                    if isinstance(item, dict):
                        item["source_file"] = file
                        item["document_type"] = doc_type
                        item["timestamp"] = ts
                        cache["data"].append(item)

            cache["processed_files"].append(file)
            save_cache(cache)


# ============================================================
# MAIN (opcional)
# ============================================================

if __name__ == "__main__":
    logger.info("Executando módulo TRANSFORM...")
