import os
import json
import re
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional


from .warehouse_models import (
    SessionLocal,
    DimClient,
    DimTime,
    DimFile,
    DimDocumentType,
    FactDocument,
)

# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("warehouse_etl")

BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_JSON_PATH = BASE_DIR / "json_extractor_output" / "data.json"

# ============================================================
# FASE 1: HELPERS (Tratamento de Dados)
# ============================================================

def clean_key(key: str) -> str:
    """Normalize keys to a consistent snake_case format.

    Examples:
        "CNPJ:" -> "cnpj"
        "Razão Social" -> "razao_social"
        "  Nome   Completo " -> "nome_completo"

    Args:
        key: Input key.

    Returns:
        Normalized key.
    """
    import unicodedata

    # Remove acentos
    nfkd = unicodedata.normalize("NFKD", key)
    no_accent = "".join(c for c in nfkd if not unicodedata.combining(c))

    # Minuscula, remove dois pontos e trim
    clean = no_accent.lower().replace(":", "").strip()

    # Qualquer bloco de espaços vira um único underscore
    clean = re.sub(r"\s+", "_", clean)

    return clean


def parse_br_date(date_str: str):
    """Parse common PT-BR/ISO date formats into a `date`.

    Accepted formats include:
        - DD/MM/YYYY
        - DD/MM/YYYY HH:MM:SS
        - YYYY-MM-DD
        - YYYY-MM-DDTHH:MM:SS.sss

    Args:
        date_str: Input date string.

    Returns:
        A `date` instance if parsed, otherwise None.
    """
    from datetime import datetime as dt

    if not date_str or not isinstance(date_str, str):
        return None

    date_str = date_str.strip()
    formats = [
        "%d/%m/%Y",
        "%d/%m/%Y %H:%M:%S",
        "%Y-%m-%d",
        "%Y-%m-%dT%H:%M:%S.%f",
    ]

    for fmt in formats:
        try:
            parsed = dt.strptime(date_str, fmt)
            return parsed.date()
        except ValueError:
            continue
    return None


def sanitize_map_value(value) -> str:
    """Convert a value to string for ClickHouse Map(String, String).

    ClickHouse Map(String, String) requires all values to be strings.

    Args:
        value: Any value.

    Returns:
        A sanitized string value (empty string for None).
    """
    if value is None:
        return ""
    return str(value).strip()

# ============================================================
# FASE 2: GERENCIAMENTO DE DIMENSÕES
# ============================================================

def get_or_create_client(session, raw_data: dict):
    """Get or create a client dimension record.

    Attempts to find a common identifier (CNPJ/CPF variants) in the raw payload.

    Args:
        session: SQLAlchemy session.
        raw_data: Raw document payload.

    Returns:
        The client dimension ID if resolved/created, otherwise None.
    """
    keys_to_check = ["cnpj", "cpf", "cnpj_emitente", "cnpj_destinatario"]
    identifier = None
    name = "Desconhecido"

    normalized_data = {clean_key(k): v for k, v in raw_data.items()}

    for key in keys_to_check:
        val = normalized_data.get(key)
        if val:
            identifier = val
            break

    name_keys = ["razao_social", "nome", "nome_profissional", "nome_fantasia"]
    for key in name_keys:
        val = normalized_data.get(key)
        if val:
            name = val
            break

    if not identifier:
        return None

    client = session.query(DimClient).filter_by(cnpj=identifier).first()
    if not client:
        client = DimClient(
            cnpj=identifier,
            razao_social=name[:255],
            created_at=datetime.utcnow(),
        )
        session.add(client)
        session.flush()

    return client.id


def get_or_create_time(session, date_obj):
    """Get or create a time dimension record.

    Args:
        session: SQLAlchemy session.
        date_obj: Python `date` instance.

    Returns:
        The time dimension ID if resolved/created, otherwise None.
    """
    if not date_obj:
        return None

    time_dim = session.query(DimTime).filter_by(date=date_obj).first()
    if not time_dim:
        time_dim = DimTime(
            date=date_obj,
            year=date_obj.year,
            month=date_obj.month,
            day=date_obj.day,
            quarter=(date_obj.month - 1) // 3 + 1,
            day_of_week=date_obj.isoweekday(),
            month_name=date_obj.strftime("%B"),
        )
        session.add(time_dim)
        session.flush()

    return time_dim.id


def get_or_create_file(session, filename, source="Upload"):
    file_dim = session.query(DimFile).filter_by(filename=filename).first()

    if not file_dim:
        file_dim = DimFile(
            filename=filename,
            source=source,
            file_type="PDF/Extract",
            ingested_at=datetime.utcnow(),
        )
        session.add(file_dim)
        session.flush()

    return file_dim.id

# ============================================================
# FASE 3: EXECUÇÃO DO ETL
# ============================================================

def load_data_from_json(json_path: Path = DEFAULT_JSON_PATH):
    """Load extracted JSON records into ClickHouse DW tables.

    Args:
        json_path: Path to the JSON file (default points to the extractor output).
    """
    session = SessionLocal()

    try:
        if not json_path.exists():
            logger.error(f"[ETL] Arquivo JSON não encontrado: {json_path}")
            return

        with json_path.open("r", encoding="utf-8") as f:
            payload = json.load(f)

        data_list = payload.get("data", []) if isinstance(payload, dict) else payload
        logger.info(f"[ETL] Iniciando processamento de {len(data_list)} registros...")

        # Cache de tipos de documento
        doc_types = {
            re.sub(r"\s+", " ", dt.name.rstrip("\x00").strip()).lower(): dt.id
            for dt in session.query(DimDocumentType).all()
        }

        logger.debug("[DEBUG] Chaves de tipo de documento normalizadas:")
        for key in doc_types.keys():
            logger.debug(f"  - '{key}'")

        count = 0
        for row in data_list:
            # A. Preparação dos Dados
            doc_type_name_raw = row.get("document_type", "Desconhecido")
            doc_type_name = re.sub(r"\s+", " ", doc_type_name_raw.strip()).lower()

            logger.debug(f"[DEBUG] Buscando doc_type='{doc_type_name}' (Original: '{doc_type_name_raw}')")

            filename = row.get("source_file", "unknown_file")

            date_str = (
                row.get("data_emissao")
                or row.get("data_entrega")
                or row.get("data_casamento")
                or row.get("extraction_timestamp")
            )
            date_obj = parse_br_date(date_str)

            # B. Dimensões
            doc_type_id = doc_types.get(doc_type_name)
            if doc_type_id is None:
                logger.warning(
                    f"[ETL] Tipo de documento '{doc_type_name_raw}' não encontrado na dimensão. Pulando."
                )
                continue

            file_id = get_or_create_file(session, filename)
            client_id = get_or_create_client(session, row)
            time_id = get_or_create_time(session, date_obj)

            # *** Idempotência: não duplicar fato para mesmo file + doc_type ***
            existing_fact = (
                session.query(FactDocument.id)
                .filter_by(file_id=file_id, document_type_id=doc_type_id)
                .first()
            )

            if existing_fact:
                logger.info(
                    f"[ETL] Já existe FactDocument para file='{filename}' "
                    f"e doc_type='{doc_type_name_raw}'. Pulando inserção."
                )
                continue

            # C. Mapa de conteúdo (só chega aqui se NÃO existir ainda)
            content_map = {}
            for k, v in row.items():
                clean_k = clean_key(k)
                clean_v = sanitize_map_value(v)
                content_map[clean_k] = clean_v


            # D. Fato
            fact = FactDocument(
                client_id=client_id,
                document_type_id=doc_type_id,
                time_id=time_id,
                file_id=file_id,
                data_value=content_map,
                status="processed",
                raw_identifier=content_map.get("numero_certidao")
                or content_map.get("chave_acesso"),
            )

            session.add(fact)
            session.flush()
            count += 1

            if count % 100 == 0:
                session.commit()
                logger.info(f"[ETL] Processados {count} registros...")

        session.commit()
        logger.info(f"[ETL] Concluído! Total de documentos inseridos: {count}")

    except Exception as e:
        session.rollback()
        logger.error(f"[ETL] Erro fatal: {e}", exc_info=True)
        raise
    finally:
        session.close()

# ============================================================
# FUNÇÃO DE ALTO NÍVEL PARA O main.py
# ============================================================

def run_load_from_json():
    """High-level function used by main.py to load `data.json` into the DW."""
    load_data_from_json(DEFAULT_JSON_PATH)

# Execução direta (para testes isolados)
def main():
    run_load_from_json()

if __name__ == "__main__":
    main()  # pragma: no cover
