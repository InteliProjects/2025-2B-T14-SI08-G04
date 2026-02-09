import logging
import os

from .observability.metrics import MetricsConfig, PipelineMetrics, push_metrics_if_configured

from .extract.minio_ingestor import run_minio_ingestion
from .transform.pdf_to_text import run_pdf_text
from .transform.llm_extractor import run_llm_extraction
from .load.warehouse_models import run_init_db
from .load.warehouse_etl import run_load_from_json
from .load.warehouse_views import run_init_views


# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("data_pipeline_main")

_METRICS = PipelineMetrics()


def run_full_pipeline() -> None:
    """Run the full end-to-end data pipeline.

    Orchestrates the following steps:
        1. EXTRACT: download files from MinIO
        2. TRANSFORM (1): convert PDFs to TXT (native extraction + OCR when needed)
        3. TRANSFORM (2): convert TXT to structured JSON via LLM
        4. LOAD (1): initialize the DW schema (tables + `dim_document_type` seed)
        5. LOAD (2): create analytical views (data cube)
        6. LOAD (3): load extracted JSON into fact/dimension tables
    """
    orchestration = os.getenv("DATAAPP_ORCHESTRATION", "cli").strip() or "cli"
    metrics_cfg = MetricsConfig.from_env(job="dataapp_pipeline", orchestration=orchestration)

    def _push_metrics() -> None:
        try:
            pushed = push_metrics_if_configured(_METRICS, config=metrics_cfg)
            if pushed:
                logger.info("📈 Métricas enviadas para Pushgateway (%s)", metrics_cfg.pushgateway_url)
        except Exception:
            logger.warning("Falha ao enviar métricas para Pushgateway", exc_info=True)

    logger.info("🚀 Iniciando pipeline completo de dados...")
    status = "success"
    try:
        # 1) EXTRACT
        logger.info("== [1/6] EXTRACT: MinIO -> diretório local ==")
        with _METRICS.observe_step(orchestration=orchestration, step="extract_minio"):
            run_minio_ingestion()
        _push_metrics()

        # 2) TRANSFORM: PDF -> TXT
        logger.info("== [2/6] TRANSFORM: PDF -> TXT ==")
        with _METRICS.observe_step(orchestration=orchestration, step="transform_pdf_to_text"):
            run_pdf_text()
        _push_metrics()

        # 3) TRANSFORM: TXT -> JSON (LLM)
        logger.info("== [3/6] TRANSFORM: TXT -> JSON (LLM) ==")
        with _METRICS.observe_step(orchestration=orchestration, step="transform_llm_extraction"):
            run_llm_extraction()
        _push_metrics()

        # 4) LOAD: criar DW (tabelas)
        logger.info("== [4/6] LOAD: Criando banco e tabelas ==")
        with _METRICS.observe_step(orchestration=orchestration, step="init_clickhouse_dw"):
            run_init_db()
        _push_metrics()

        # 5) LOAD: criar views do Data Cube
        logger.info("== [5/6] LOAD: Criando views do Data Cube ==")
        with _METRICS.observe_step(orchestration=orchestration, step="init_clickhouse_views"):
            run_init_views()
        _push_metrics()

        # 6) LOAD: carregar JSON -> fato/dim
        logger.info("== [6/6] LOAD: Carregando dados no DW ==")
        with _METRICS.observe_step(orchestration=orchestration, step="load_json_to_clickhouse"):
            run_load_from_json()
        _push_metrics()

        logger.info("✅ Pipeline concluído com sucesso!")
    except Exception:
        status = "error"
        logger.exception("❌ Pipeline falhou")
        raise
    finally:
        _METRICS.mark_pipeline_run(orchestration=orchestration, status=status)
        _push_metrics()


def main():
    """CLI entrypoint for running the full pipeline."""
    run_full_pipeline()


if __name__ == "__main__":
    main()  # pragma: no cover
