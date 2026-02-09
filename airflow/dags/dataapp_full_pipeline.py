from datetime import datetime, timedelta
import os
import sys
import logging

from src.observability.metrics import MetricsConfig, PipelineMetrics, push_metrics_if_configured

from airflow import DAG
from airflow.operators.python import PythonOperator

# ============================================================
# PATH do projeto (montado via docker-compose)
# ============================================================

PROJECT_ROOT = os.environ.get("PROJECT_ROOT", "/opt/project")

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.extract.minio_ingestor import run_minio_ingestion
from src.transform.pdf_to_text import run_pdf_text
from src.transform.llm_extractor import run_llm_extraction
from src.load.warehouse_models import run_init_db
from src.load.warehouse_etl import run_load_from_json
from src.load.warehouse_views import run_init_views

# ============================================================
# Logging da DAG
# ============================================================

logger = logging.getLogger("dataapp_airflow_dag")
logger.setLevel(logging.INFO)

_METRICS = PipelineMetrics()


def _push_airflow_metrics(*, step: str) -> None:
    cfg = MetricsConfig.from_env(job="dataapp_airflow_pipeline", orchestration="airflow")
    try:
        push_metrics_if_configured(_METRICS, config=cfg, grouping_key={"step": step})
    except Exception:
        logger.warning("Falha ao enviar métricas para Pushgateway", exc_info=True)

# ============================================================
# Default args da DAG
# ============================================================

default_args = {
    "owner": "dataapp_g04",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

# ============================================================
# Definição da DAG
# ============================================================

with DAG(
    dag_id="dataapp_full_pipeline",
    default_args=default_args,
    description="Pipeline completa do DataAPP G04 (MinIO -> TXT/JSON -> ClickHouse)",
    start_date=datetime(2025, 12, 1),
    schedule_interval="0 6 * * *",  # Roda todo dia às 06h
    catchup=False,
    tags=["dataapp", "g04", "etl"],
) as dag:

    # 1) EXTRACT - MinIO -> diretório local
    def _task_run_minio_ingestion(**context):
        logger.info("== [Airflow] Iniciando etapa EXTRACT (MinIO) ==")
        with _METRICS.observe_step(orchestration="airflow", step="extract_minio"):
            run_minio_ingestion()
        logger.info("== [Airflow] Etapa EXTRACT (MinIO) concluída ==")
        _push_airflow_metrics(step="extract_minio")

    extract_minio = PythonOperator(
        task_id="extract_minio",
        python_callable=_task_run_minio_ingestion,
        provide_context=True,
    )

    # 2) TRANSFORM - PDF -> TXT
    def _task_run_pdf_text(**context):
        logger.info("== [Airflow] Iniciando etapa TRANSFORM (PDF -> TXT) ==")
        with _METRICS.observe_step(orchestration="airflow", step="transform_pdf_to_text"):
            run_pdf_text()
        logger.info("== [Airflow] Etapa TRANSFORM (PDF -> TXT) concluída ==")
        _push_airflow_metrics(step="transform_pdf_to_text")

    pdf_to_text = PythonOperator(
        task_id="transform_pdf_to_text",
        python_callable=_task_run_pdf_text,
        provide_context=True,
    )

    # 3) TRANSFORM - TXT -> JSON via LLM
    def _task_run_llm_extraction(**context):
        logger.info("== [Airflow] Iniciando etapa TRANSFORM (TXT -> JSON via LLM) ==")
        with _METRICS.observe_step(orchestration="airflow", step="transform_llm_extraction"):
            run_llm_extraction()
        logger.info("== [Airflow] Etapa TRANSFORM (TXT -> JSON via LLM) concluída ==")
        _push_airflow_metrics(step="transform_llm_extraction")

    llm_extraction = PythonOperator(
        task_id="transform_llm_extraction",
        python_callable=_task_run_llm_extraction,
        provide_context=True,
    )

    # 4) LOAD - Init DW (criar DB + tabelas + seed)
    def _task_run_init_db(**context):
        logger.info("== [Airflow] Iniciando etapa LOAD (init DW) ==")
        with _METRICS.observe_step(orchestration="airflow", step="init_clickhouse_dw"):
            run_init_db()
        logger.info("== [Airflow] Etapa LOAD (init DW) concluída ==")
        _push_airflow_metrics(step="init_clickhouse_dw")

    init_dw = PythonOperator(
        task_id="init_clickhouse_dw",
        python_callable=_task_run_init_db,
        provide_context=True,
    )

    # 5) LOAD - Criar views do Data Cube (DataAPP)
    def _task_run_init_views(**context):
        logger.info("== [Airflow] Iniciando etapa LOAD (views do Data Cube) ==")
        with _METRICS.observe_step(orchestration="airflow", step="init_clickhouse_views"):
            run_init_views()
        logger.info("== [Airflow] Etapa LOAD (views do Data Cube) concluída ==")
        _push_airflow_metrics(step="init_clickhouse_views")

    init_views = PythonOperator(
        task_id="init_clickhouse_views",
        python_callable=_task_run_init_views,
        provide_context=True,
    )

    # 6) LOAD - Carregar JSON -> Fact/Dim
    def _task_run_load_from_json(**context):
        logger.info("== [Airflow] Iniciando etapa LOAD (JSON -> ClickHouse) ==")
        with _METRICS.observe_step(orchestration="airflow", step="load_json_to_clickhouse"):
            run_load_from_json()
        logger.info("== [Airflow] Etapa LOAD (JSON -> ClickHouse) concluída ==")
        _push_airflow_metrics(step="load_json_to_clickhouse")

    load_dw = PythonOperator(
        task_id="load_json_to_clickhouse",
        python_callable=_task_run_load_from_json,
        provide_context=True,
    )

    # Dependências da pipeline
    extract_minio >> pdf_to_text >> llm_extraction >> init_dw >> init_views >> load_dw
