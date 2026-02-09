import os
import json
import datetime
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Carregar .env
load_dotenv()

# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("llm_extractor")

# ============================================================
# CONFIGURAÇÃO DE PATHS
# ============================================================

SRC_DIR = Path(__file__).resolve().parents[1]

EXTRACTION_PLAN_PATH = SRC_DIR / "plan.json"
EXTRACTOR_PROMPT_PATH = SRC_DIR / "prompts" / "extractor_prompt_granular.md"
JSON_OUTPUT_FILE = SRC_DIR / "json_extractor_output" / "data.json"

# Diretório base dos .txt gerados pelo pdf_to_text
TXT_BASE_DIR = Path(os.getenv("DOWNLOAD_OUTPUT_DIR", "../data")).resolve()

# ============================================================
# CONFIGURAÇÃO DA LLM
# ============================================================

_llm_client = None
_llm_client_config = None


def _require_llm_config() -> tuple[str, str]:
    api_key = os.getenv("LLM_API_KEY")
    model = os.getenv("LLM_MODEL")
    if not api_key or not model:
        raise RuntimeError(
            "Defina LLM_API_KEY e LLM_MODEL no .env para usar o extrator LLM."
        )
    return api_key, model


def _get_llm_client():
    global _llm_client, _llm_client_config

    api_key, model = _require_llm_config()
    config = (api_key, model)

    if _llm_client is not None and _llm_client_config == config:
        return _llm_client

    import google.generativeai as genai

    genai.configure(api_key=api_key)
    _llm_client = genai.GenerativeModel(model)
    _llm_client_config = config
    return _llm_client

# ============================================================
# MAPEAMENTO de pastas → document_type
# ============================================================

FOLDER_TO_DOCUMENT_TYPE = {
    "CADESP": "CADESP",
    "Cert. Débitos não inscritos ICMS": "Cert. Débitos não inscritos ICMS",
    "Certidão de casamento": "Certidão de casamento",
    "CRC": "CRC",
    "CTM": "CTM",
    "Relatório Contas a pagar": "Relatório Contas a pagar",
    "Relatório Contas a receber": "Relatório Contas a receber",
    "Relatório Gerencial": "Relatório Gerencial",
    "IBGE": "IBGE",
    "Recibo SPED Fiscal": "Recibo SPED Fiscal",
    "XML compras e vendas  CTE  SERVIÇOS": "XML compras e vendas  CTE  SERVIÇOS",
}

# ============================================================
# LLM API
# ============================================================

def call_llm_api(prompt: str, max_retries: int = 3) -> Optional[str]:
    """Call the configured LLM with retries.

    Args:
        prompt: Full prompt string.
        max_retries: Number of retry attempts.

    Returns:
        The response text if successful, otherwise None.
    """
    client = _get_llm_client()
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"[LLM] Tentativa {attempt}/{max_retries}")

            response = client.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.0,
                    "max_output_tokens": 8192,
                },
            )

            if not hasattr(response, "text"):
                logger.warning("[LLM] Resposta sem .text")
                continue

            return response.text

        except Exception as e:
            logger.warning(f"[LLM] Erro: {e}")

    logger.error("[LLM] Falhou após todas as tentativas.")
    return None

# ============================================================
# CARREGAR PLANO & PROMPT
# ============================================================

def load_extraction_plan() -> Dict[str, Any]:
    """Load and index the extraction plan by document type.

    Returns:
        A mapping document_type -> plan item.
    """
    with open(EXTRACTION_PLAN_PATH, "r", encoding="utf-8") as f:
        plan = json.load(f)

    plans_list = plan.get("plan", [])
    plan_by_type = {item["document_type"]: item for item in plans_list}

    logger.info(f"[PLAN] Tipos carregados: {list(plan_by_type.keys())}")
    return plan_by_type


def load_prompt_template() -> str:
    """Load the LLM prompt template from disk."""
    return EXTRACTOR_PROMPT_PATH.read_text(encoding="utf-8")

# ============================================================
# CACHE EM DISCO
# ============================================================

def load_cache() -> Dict[str, Any]:
    """Load the on-disk extraction cache (or create an empty cache)."""
    if not JSON_OUTPUT_FILE.exists():
        logger.info("[CACHE] Criando novo cache vazio.")
        return {"processed_files": [], "data": []}

    try:
        app_data = json.loads(JSON_OUTPUT_FILE.read_text(encoding="utf-8"))
        app_data.setdefault("processed_files", [])
        app_data.setdefault("data", [])
        return app_data

    except Exception as e:
        logger.warning(f"[CACHE] Erro lendo cache, recriando. {e}")
        return {"processed_files": [], "data": []}


def save_cache(app_data: Dict[str, Any]) -> None:
    """Persist the extraction cache atomically to disk."""
    JSON_OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = JSON_OUTPUT_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(app_data, ensure_ascii=False, indent=4), encoding="utf-8")
    os.replace(tmp, JSON_OUTPUT_FILE)
    logger.info(f"[CACHE] Atualizado → {JSON_OUTPUT_FILE}")

# ============================================================
# PARSE DO RETORNO LLM
# ============================================================

def clean_llm_json_response(raw: str) -> Optional[Any]:
    """Parse a JSON payload from an LLM response.

    The LLM may wrap JSON inside Markdown code fences. This function strips
    code fences and attempts to decode JSON.

    Args:
        raw: Raw LLM response text.

    Returns:
        Parsed JSON (dict/list) if successful, otherwise None.
    """
    if not raw:
        return None

    text = raw.strip()

    if text.startswith("```json"):
        text = text[len("```json"):].strip()
        if text.endswith("```"):
            text = text[:-3].strip()
    elif text.startswith("```"):
        text = text[3:].strip()
        if text.endswith("```"):
            text = text[:-3].strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        logger.error("[LLM_PARSE] Erro ao parsear JSON")
        logger.debug(text[:1000])
        return None

# ============================================================
# INFERÊNCIA DO TIPO DO DOCUMENTO
# ============================================================

def infer_document_type_from_path(root: str) -> str:
    """Infer document type from a folder name."""
    folder = os.path.basename(root)
    return FOLDER_TO_DOCUMENT_TYPE.get(folder, folder)

# ============================================================
# PIPELINE PRINCIPAL
# ============================================================

def llm_extract_from_txt(txt_dir: Path = TXT_BASE_DIR):
    """Run LLM-based extraction over all `.txt` files under a directory.

    Args:
        txt_dir: Base directory containing the extracted TXT files.
    """
    _require_llm_config()
    logger.info(f"[LLM] Iniciando extração em: {txt_dir}")

    plan_by_type = load_extraction_plan()
    prompt_template = load_prompt_template()
    cache = load_cache()
    processed = set(cache["processed_files"])

    txt_files = [p for p in txt_dir.rglob("*.txt")]
    logger.info(f"[LLM] Total de TXT encontrados: {len(txt_files)}")

    processed_now = 0

    for txt_path in txt_files:
        filename = txt_path.name

        if filename in processed:
            continue

        logger.info(f"[FILE] Processando {filename}")

        try:
            content = txt_path.read_text(encoding="utf-8")
        except Exception as e:
            logger.error(f"[ERRO] Falha ao ler {txt_path}: {e}")
            continue

        doc_type = infer_document_type_from_path(txt_path.parent)
        plan = plan_by_type.get(doc_type)

        if not plan:
            logger.warning(f"[PLAN] Nenhum plano para doc_type={doc_type}")
            continue

        plan_json = json.dumps(plan, ensure_ascii=False, indent=2)

        final_prompt = (
            prompt_template
            .replace("<<DOCUMENT_TEXT_CHUNK>>", content)
            .replace("<<FIELDS_TO_EXTRACT_JSON>>", plan_json)
        )

        raw = call_llm_api(final_prompt)
        if not raw:
            logger.error("[LLM] Resposta vazia")
            continue

        parsed = clean_llm_json_response(raw)
        if parsed is None:
            continue

        timestamp = datetime.datetime.now().isoformat()

        if isinstance(parsed, dict):
            parsed = [parsed]

        for item in parsed:
            if not isinstance(item, dict):
                continue
            item["source_file"] = filename
            item["document_type"] = doc_type
            item["extraction_timestamp"] = timestamp
            cache["data"].append(item)

        cache["processed_files"].append(filename)
        processed.add(filename)
        processed_now += 1

        save_cache(cache)

    logger.info(
        f"[LLM] Finalizado. Registros totais={len(cache['data'])} | Novos nesta execução={processed_now}"
    )

# ============================================================
# FUNÇÃO DE ALTO NÍVEL PARA O main.py
# ============================================================

def run_llm_extraction():
    """High-level function used by main.py to run the LLM extraction step."""
    llm_extract_from_txt()

# ============================================================
# EXECUÇÃO DIRETA
# ============================================================

def main():
    run_llm_extraction()

if __name__ == "__main__":
    main()  # pragma: no cover
