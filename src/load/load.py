import os
import re
import uuid
import json
from datetime import datetime, date
from dotenv import load_dotenv

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    text
)

from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# Tipos avançados do ClickHouse
from clickhouse_sqlalchemy.types import Map, Nullable, UInt32, Float32
from clickhouse_sqlalchemy.engines import MergeTree
from sqlalchemy.dialects.postgresql import UUID

load_dotenv()

# ============================================================
# 1. CONFIGURAÇÃO DO BANCO
# ============================================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "clickhouse+native://default:@localhost:9000/DATABASE_G04"
)

DB_SCHEMA = os.getenv("DB_SCHEMA", "DATABASE_G04")

if 'clickhouse+native' in DATABASE_URL:
    print("Aviso: Alterando dialeto para HTTP (porta 8123)...")
    DATABASE_URL = DATABASE_URL.replace('clickhouse+native', 'clickhouse+http').replace(':9000', ':8123')

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# ============================================================
# 2. DIMENSÕES
# ============================================================

class DimClient(Base):
    __tablename__ = "dim_client"
    __table_args__ = (
        MergeTree(order_by=('id',)),
        {"schema": DB_SCHEMA}
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cnpj = Column(String(18), nullable=False)
    razao_social = Column(String(255), nullable=False)
    nome_fantasia = Column(String(255))
    segmento = Column(String(255))
    porte = Column(String(50))
    status = Column(String(50))

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    documents = relationship("FactDocument", back_populates="client")


class DimDocumentType(Base):
    __tablename__ = "dim_document_type"
    __table_args__ = (
        MergeTree(order_by=('id',)),
        {"schema": DB_SCHEMA}
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    target_table = Column(String(255))
    file_format = Column(String(100))
    schema_json = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    documents = relationship("FactDocument", back_populates="document_type")


class DimTime(Base):
    __tablename__ = "dim_time"
    __table_args__ = (
        MergeTree(order_by=('id',)),
        {"schema": DB_SCHEMA}
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    date = Column(Date, nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    day = Column(Integer, nullable=False)
    quarter = Column(Integer, nullable=False)
    month_name = Column(String(20))
    day_of_week = Column(Integer)

    documents = relationship("FactDocument", back_populates="time")


class DimFile(Base):
    __tablename__ = "dim_file"
    __table_args__ = (
        MergeTree(order_by=('id',)),
        {"schema": DB_SCHEMA}
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String, nullable=False)
    file_type = Column(String(100))
    source = Column(String(255))
    hash = Column(String(255))
    ingested_at = Column(DateTime, default=datetime.utcnow)

    documents = relationship("FactDocument", back_populates="file")


# ============================================================
# 3. FATO
# ============================================================

class FactDocument(Base):
    __tablename__ = "fact_document"
    __table_args__ = (
        MergeTree(order_by=('document_type_id', 'client_id', 'processed_at')),
        {"schema": DB_SCHEMA}
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    client_id = Column(UUID(as_uuid=True), ForeignKey(f"{DB_SCHEMA}.dim_client.id"))
    document_type_id = Column(UUID(as_uuid=True), ForeignKey(f"{DB_SCHEMA}.dim_document_type.id"), nullable=False)
    time_id = Column(UUID(as_uuid=True), ForeignKey(f"{DB_SCHEMA}.dim_time.id"))
    file_id = Column(UUID(as_uuid=True), ForeignKey(f"{DB_SCHEMA}.dim_file.id"))

    data_value = Column(Map(String, String), nullable=False)

    raw_identifier = Column(String(255))
    status = Column(String(100))
    processed_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("DimClient", back_populates="documents")
    document_type = relationship("DimDocumentType", back_populates="documents")
    time = relationship("DimTime", back_populates="documents")
    file = relationship("DimFile", back_populates="documents")


# ============================================================
# 4. PLAN.JSON – CARREGADO AQUI
# ============================================================

with open(f"{os.getcwd()}/plan.json", "r", encoding="utf-8") as f:
    EXTRACTION_PLAN = json.load(f)


# ============================================================
# 5. POPULAR DIM_DOCUMENT_TYPE
# ============================================================

def seed_document_types(session):

    existing = {d.name for d in session.query(DimDocumentType).all()}

    for item in EXTRACTION_PLAN["plan"]:
        name = item["document_type"]

        if name in existing:
            continue

        doc_type = DimDocumentType(
            name=name,
            target_table=item.get("target_table"),
            file_format=item.get("file_format"),
            schema_json=json.dumps({
                "entities_to_extract": item.get("entities_to_extract", []),
                "target_table": item.get("target_table"),
                "file_format": item.get("file_format"),
            })
        )
        session.add(doc_type)

    session.commit()
    print("[seed] dim_document_type populada.")


# ============================================================
# 6. INIT DB
# ============================================================

def init_db():

    db_url_parts = DATABASE_URL.split('/')
    root_url = '/'.join(db_url_parts[:-1])

    print(f"[db] Conectando a {root_url}")
    root_engine = create_engine(root_url)

    with root_engine.connect() as connection:
        connection.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_SCHEMA}"))

    Base.metadata.create_all(engine)

    session = SessionLocal()
    seed_document_types(session)
    session.close()


# ============================================================
# 7. HELPERS
# ============================================================

def clean_key(key: str) -> str:
    import unicodedata
    nfkd = unicodedata.normalize('NFKD', key)
    no_accent = "".join([c for c in nfkd if not unicodedata.combining(c)])
    return (
        no_accent.lower()
        .replace(':', '')
        .strip()
        .replace(' ', '_')
    )


def parse_br_date(date_str: str):
    if not date_str or not isinstance(date_str, str):
        return None
    date_str = date_str.strip()

    formats = [
        "%d/%m/%Y",
        "%d/%m/%Y %H:%M:%S",
        "%Y-%m-%d",
        "%Y-%m-%dT%H:%M:%S.%f"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    return None


def sanitize_map_value(v):
    if v is None:
        return ""
    return str(v).strip()


# ============================================================
# 8. DIMENSION HELPERS
# ============================================================

def get_or_create_client(session, row: dict):
    keys = ['cnpj', 'cpf', 'cnpj_emitente', 'cnpj_destinatario']
    norm = {clean_key(k): v for k, v in row.items()}
    ident = None
    name = "Desconhecido"

    for k in keys:
        if norm.get(k):
            ident = norm[k]
            break

    name_keys = ['razao_social', 'nome', 'nome_profissional', 'nome_fantasia']
    for k in name_keys:
        if norm.get(k):
            name = norm[k]
            break

    if not ident:
        return None

    c = session.query(DimClient).filter_by(cnpj=ident).first()
    if not c:
        c = DimClient(
            cnpj=ident,
            razao_social=name[:255]
        )
        session.add(c)
        session.flush()
    return c.id


def get_or_create_time(session, date_obj):
    if not date_obj:
        return None

    t = session.query(DimTime).filter_by(date=date_obj).first()
    if not t:
        t = DimTime(
            date=date_obj,
            year=date_obj.year,
            month=date_obj.month,
            day=date_obj.day,
            quarter=(date_obj.month - 1) // 3 + 1,
            day_of_week=date_obj.isoweekday(),
            month_name=date_obj.strftime("%B")
        )
        session.add(t)
        session.flush()
    return t.id


def get_or_create_file(session, filename, source="Upload"):
    f = session.query(DimFile).filter_by(filename=filename).first()
    if not f:
        f = DimFile(
            filename=filename,
            source=source,
            file_type="PDF/Extract"
        )
        session.add(f)
        session.flush()
    return f.id


# ============================================================
# 9. EXECUÇÃO DO ETL
# ============================================================

def load_data_from_json(json_path: str):

    session = SessionLocal()

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            payload = json.load(f)

        data_list = payload.get("data", payload)

        print(f"[ETL] Processando {len(data_list)} registros...")

        doc_types = {
            re.sub(r'\s+', ' ', d.name.strip()).lower(): d.id
            for d in session.query(DimDocumentType).all()
        }

        count = 0

        for row in data_list:

            doc_name_raw = row.get("document_type", "Desconhecido")
            doc_name = re.sub(r'\s+', ' ', doc_name_raw.strip()).lower()

            dt_id = doc_types.get(doc_name)
            if not dt_id:
                print(f"[WARN] Tipo '{doc_name_raw}' não encontrado.")
                continue

            filename = row.get("source_file", "unknown_file")

            date_str = row.get('data_emissao') or row.get('data_entrega') or \
                        row.get('data_casamento') or row.get('extraction_timestamp')

            date_obj = parse_br_date(date_str)

            file_id = get_or_create_file(session, filename)
            client_id = get_or_create_client(session, row)
            time_id = get_or_create_time(session, date_obj)

            content_map = {
                clean_key(k): sanitize_map_value(v)
                for k, v in row.items()
            }

            fact = FactDocument(
                client_id=client_id,
                document_type_id=dt_id,
                time_id=time_id,
                file_id=file_id,
                data_value=content_map,
                status="processed",
                raw_identifier=content_map.get("numero_certidao")
            )

            session.add(fact)
            session.flush()

            count += 1
            if count % 100 == 0:
                session.commit()
                print(f"[ETL] {count} registros inseridos...")

        session.commit()
        print(f"[ETL] Finalizado! Total: {count}")

    except Exception as e:
        session.rollback()
        print(f"[ETL] Erro: {e}")
        raise

    finally:
        session.close()


# ============================================================
# 10. MAIN
# ============================================================

if __name__ == "__main__":

    if not os.path.exists("../json_extractor_output/data.json"):
        print("data.json não encontrado.")
    else:
        load_data_from_json("../json_extractor_output/data.json")
