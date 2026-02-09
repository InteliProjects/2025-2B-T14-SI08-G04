# src/load/warehouse_views.py

from sqlalchemy import text
from .warehouse_models import engine, DB_SCHEMA


def create_views():
    """Create (or ensure) analytical views in the database."""
    with engine.begin() as conn:
        # 1) Mirror view for dim_client
        conn.execute(text(f"""
        CREATE VIEW IF NOT EXISTS {DB_SCHEMA}.vw_dim_client AS
        SELECT
            id,
            cnpj,
            razao_social,
            nome_fantasia,
            segmento,
            porte,
            status,
            created_at,
            updated_at
        FROM {DB_SCHEMA}.dim_client
        ;
        """))

        # 2) Mirror view for dim_document_type
        conn.execute(text(f"""
        CREATE VIEW IF NOT EXISTS {DB_SCHEMA}.vw_dim_document_type AS
        SELECT
            id,
            name,
            target_table,
            file_format,
            schema_json,
            created_at
        FROM {DB_SCHEMA}.dim_document_type
        ;
        """))

        # 3) Mirror view for dim_time
        conn.execute(text(f"""
        CREATE VIEW IF NOT EXISTS {DB_SCHEMA}.vw_dim_time AS
        SELECT
            id,
            date,
            year,
            month,
            day,
            quarter,
            month_name,
            day_of_week
        FROM {DB_SCHEMA}.dim_time
        ;
        """))

        # 4) Mirror view for dim_file
        conn.execute(text(f"""
        CREATE VIEW IF NOT EXISTS {DB_SCHEMA}.vw_dim_file AS
        SELECT
            id,
            filename,
            file_type,
            source,
            hash,
            ingested_at
        FROM {DB_SCHEMA}.dim_file
        ;
        """))

        # 5) Mirror view for fact_document
        conn.execute(text(f"""
        CREATE VIEW IF NOT EXISTS {DB_SCHEMA}.vw_fact_document AS
        SELECT
            id,
            client_id,
            document_type_id,
            time_id,
            file_id,
            data_value,
            raw_identifier,
            status,
            processed_at
        FROM {DB_SCHEMA}.fact_document
        ;
        """))

        # 6) Convenience view: fact + all dimensions enriched
        conn.execute(text(f"""
        CREATE VIEW IF NOT EXISTS {DB_SCHEMA}.vw_documents_enriched AS
        SELECT
            f.id                           AS fact_id,
            f.data_value                   AS data_value,
            f.status                       AS fact_status,
            f.raw_identifier               AS raw_identifier,
            f.processed_at                 AS processed_at,

            c.id                           AS client_id,
            c.cnpj                         AS client_cnpj,
            c.razao_social                 AS client_legal_name,
            c.nome_fantasia                AS client_trade_name,
            c.segmento                     AS client_segment,
            c.porte                        AS client_size,
            c.status                       AS client_status,

            dt.id                          AS document_type_id,
            dt.name                        AS document_type_name,
            dt.target_table                AS document_type_target_table,
            dt.file_format                 AS document_type_file_format,

            t.id                           AS time_id,
            t.date                         AS reference_date,
            t.year                         AS reference_year,
            t.month                        AS reference_month,
            t.day                          As reference_day,
            t.quarter                      AS reference_quarter,
            t.month_name                   AS reference_month_name,
            t.day_of_week                  AS reference_day_of_week,

            df.id                          AS file_id,
            df.filename                    AS file_name,
            df.file_type                   AS file_type,
            df.source                      AS file_source,
            df.hash                        AS file_hash,
            df.ingested_at                 AS file_ingested_at
        FROM {DB_SCHEMA}.fact_document f
        LEFT JOIN {DB_SCHEMA}.dim_client        c  ON c.id  = f.client_id
        LEFT JOIN {DB_SCHEMA}.dim_document_type dt ON dt.id = f.document_type_id
        LEFT JOIN {DB_SCHEMA}.dim_time          t  ON t.id  = f.time_id
        LEFT JOIN {DB_SCHEMA}.dim_file          df ON df.id = f.file_id
        ;
        """))

    print("[views] Dimension and fact views successfully created/ensured.")


def run_init_views():
    """High-level function used by main.py or the Airflow DAG."""
    create_views()


if __name__ == "__main__":
    run_init_views()  # pragma: no cover
