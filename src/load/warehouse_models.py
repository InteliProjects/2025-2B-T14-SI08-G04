import os
import json
import uuid
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    text,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

from clickhouse_sqlalchemy.types import Map
from clickhouse_sqlalchemy.engines import MergeTree

# ============================================================
# CONFIGURAÇÃO
# ============================================================

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]
PLAN_PATH = BASE_DIR / "plan.json"

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "clickhouse+http://default:@localhost:8123/DATABASE_G04"
)
DB_SCHEMA = os.getenv("DB_SCHEMA", "DATABASE_G04")

# Ajuste se vier como native
if "clickhouse+native" in DATABASE_URL:
    print("Aviso: Alterando dialeto de native para http.")
    DATABASE_URL = DATABASE_URL.replace("clickhouse+native", "clickhouse+http").replace(":9000", ":8123")

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

def uuid_str():
    """Generate a UUID4 string (36 chars)."""
    return str(uuid.uuid4())

# ============================================================
# DIMENSÕES
# ============================================================

class DimClient(Base):
    __tablename__ = "dim_client"
    __table_args__ = (MergeTree(order_by=("id",)), {"schema": DB_SCHEMA})

    id = Column(String(36), primary_key=True, default=uuid_str)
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
    __table_args__ = (MergeTree(order_by=("id",)), {"schema": DB_SCHEMA})

    id = Column(String(36), primary_key=True, default=uuid_str)
    name = Column(String(255), nullable=False)
    target_table = Column(String(255))
    file_format = Column(String(100))
    schema_json = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    documents = relationship("FactDocument", back_populates="document_type")


class DimTime(Base):
    __tablename__ = "dim_time"
    __table_args__ = (MergeTree(order_by=("id",)), {"schema": DB_SCHEMA})

    id = Column(String(36), primary_key=True, default=uuid_str)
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
    __table_args__ = (MergeTree(order_by=("id",)), {"schema": DB_SCHEMA})

    id = Column(String(36), primary_key=True, default=uuid_str)
    filename = Column(String, nullable=False)
    file_type = Column(String(100))
    source = Column(String(255))
    hash = Column(String(255))
    ingested_at = Column(DateTime, default=datetime.utcnow)

    documents = relationship("FactDocument", back_populates="file")

# ============================================================
# FATO 
# ============================================================

class FactDocument(Base):
    __tablename__ = "fact_document"
    __table_args__ = (
        MergeTree(order_by=("document_type_id", "client_id", "processed_at")),
        {"schema": DB_SCHEMA},
    )

    id = Column(String(36), primary_key=True, default=uuid_str)

    client_id = Column(String(36), ForeignKey(f"{DB_SCHEMA}.dim_client.id"))
    document_type_id = Column(String(36), ForeignKey(f"{DB_SCHEMA}.dim_document_type.id"), nullable=False)
    time_id = Column(String(36), ForeignKey(f"{DB_SCHEMA}.dim_time.id"))
    file_id = Column(String(36), ForeignKey(f"{DB_SCHEMA}.dim_file.id"))

    data_value = Column(Map(String, String), nullable=False)

    raw_identifier = Column(String, nullable=True) 

    status = Column(String(100))
    processed_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("DimClient", back_populates="documents")
    document_type = relationship("DimDocumentType", back_populates="documents")
    time = relationship("DimTime", back_populates="documents")
    file = relationship("DimFile", back_populates="documents")

# ============================================================
# SEED DO DOCUMENT TYPE
# ============================================================

with PLAN_PATH.open("r", encoding="utf-8") as f:
    EXTRACTION_PLAN = json.load(f)


def seed_document_types(session):
    """Seed `dim_document_type` from the JSON extraction plan.

    Args:
        session: SQLAlchemy session.
    """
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
            }),
        )

        session.add(doc_type)

    session.commit()


# ============================================================
# INIT DB
# ============================================================

def init_db():
    """Create schema, (re)create tables, and seed document types."""
    db_url_parts = DATABASE_URL.split("/")
    root_url = "/".join(db_url_parts[:-1])

    root_engine = create_engine(root_url)
    with root_engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_SCHEMA}"))

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    session = SessionLocal()
    try:
        seed_document_types(session)
    finally:
        session.close()


def run_init_db():
    """High-level function used by main.py to initialize the DW schema."""
    init_db()


if __name__ == "__main__":
    init_db()  # pragma: no cover
