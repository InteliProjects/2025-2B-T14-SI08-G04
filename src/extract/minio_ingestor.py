import os
import logging
import hashlib
from dataclasses import dataclass
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

from minio import Minio
from minio.error import S3Error
from dotenv import load_dotenv

# ============================================================
# 1. LOGGING & CONFIG
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("minio_ingestion")

load_dotenv()


@dataclass
class DocumentSource:
    """Document source configuration used by the MinIO ingestion step.

    Attributes:
        document_type: Canonical document type name (e.g., "CADESP").
        folder_name: Folder name under the MinIO base prefix.
        enabled: Whether this source should be ingested.
    """
    document_type: str
    folder_name: str
    enabled: bool = True


# ============================================================
# 2. CONFIGURAÇÃO DOS DOCUMENTOS (MAPEIA PLANO <-> MINIO)
# ============================================================

DOCUMENT_SOURCES: List[DocumentSource] = [
    DocumentSource("CADESP", "CADESP"),
    DocumentSource("Cert. Débitos não inscritos ICMS", "Cert. Débitos não inscritos ICMS"),
    DocumentSource("CERTIDAO_CASAMENTO", "Certidão de casamento"),
    DocumentSource("CRC", "CRC"),
    DocumentSource("CTM", "CTM"),
    DocumentSource("Relatório Contas a pagar", "Relatório Contas a pagar"),
    DocumentSource("Relatório Contas a receber", "Relatório Contas a receber"),
    DocumentSource("Relatório Gerencial", "Relatório Gerencial"),
    DocumentSource("IBGE", "IBGE"),
    DocumentSource("Recibo SPED Fiscal", "Recibo SPED Fiscal"),
    DocumentSource("XML compras e vendas  CTE  SERVIÇOS", "XML compras e vendas  CTE  SERVIÇOS"),
]


# ============================================================
# 3. CLASSE RESPONSÁVEL PELA INGESTÃO
# ============================================================

class MinioIngestor:
    """Download documents from MinIO into a local folder.

    This class lists objects under a base prefix, downloads them (with retries),
    and keeps the same folder structure locally.
    """
    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket_name: str,
        base_folder: str,
        output_dir: str = "./data",
        secure: bool = True,
        max_workers: int = 4,
        max_retries: int = 3,
    ):
        self.bucket_name = bucket_name
        self.base_folder = base_folder.rstrip("/")
        self.output_dir = output_dir
        self.max_workers = max_workers
        self.max_retries = max_retries

        os.makedirs(self.output_dir, exist_ok=True)

        self.client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure,
        )

    # -------------------------------
    # Util: calcular hash do arquivo
    # -------------------------------
    @staticmethod
    def _calculate_file_hash(path: str, chunk_size: int = 8192) -> Optional[str]:
        """Compute the SHA-256 hash of a file.

        Args:
            path: Local file path.
            chunk_size: Read chunk size in bytes.

        Returns:
            The hex digest string, or None if the file does not exist.
        """
        if not os.path.exists(path):
            logger.warning(f"[HASH] Arquivo não encontrado para hash, pulando: {path}")
            return None

        sha256 = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    # -------------------------------
    # Download de um único objeto
    # -------------------------------
    def _download_object(self, object_name: str) -> Optional[str]:
        """Download a single object from MinIO with retries.

        Args:
            object_name: Full object key in MinIO.

        Returns:
            Local file path if downloaded (or already present), otherwise None.
        """
        # Preserva estrutura de pastas abaixo de base_folder
        relative_path = object_name.replace(self.base_folder + "/", "", 1)
        local_path = os.path.join(self.output_dir, relative_path)

        # Cria diretórios locais necessários
        os.makedirs(os.path.dirname(local_path), exist_ok=True)

        # Se o arquivo já existe, não baixa novamente (deduplicação simples)
        if os.path.exists(local_path):
            logger.info(f"[SKIP] Arquivo já existe localmente, pulando: {local_path}")
            return local_path

        attempts = 0
        while attempts < self.max_retries:
            attempts += 1
            try:
                logger.info(f"[DOWNLOAD] {object_name} -> {local_path} (tentativa {attempts})")
                self.client.fget_object(self.bucket_name, object_name, local_path)

                if not os.path.exists(local_path):
                    # caso raro: fget_object falhou silenciosamente
                    logger.warning(
                        f"[WARN] Após fget_object o arquivo ainda não existe: {local_path}"
                    )
                    continue

                logger.info(f"[OK] Download concluído: {object_name}")

                file_hash = self._calculate_file_hash(local_path)
                if file_hash:
                    logger.debug(f"[HASH] {local_path} sha256={file_hash}")

                return local_path

            except S3Error as e:
                logger.warning(
                    f"[ERRO] (S3) Falha ao baixar {object_name} "
                    f"(tentativa {attempts}/{self.max_retries}): {e}"
                )
            except Exception as e:
                # captura erros como FileNotFoundError no rename interno do MinIO
                logger.warning(
                    f"[ERRO] (LOCAL) Falha ao baixar {object_name} "
                    f"(tentativa {attempts}/{self.max_retries}): {e}"
                )
                # se sobrou .part.minio, tenta limpar
                tmp_part = local_path + ".part.minio"
                if os.path.exists(tmp_part):
                    try:
                        os.remove(tmp_part)
                    except OSError:
                        pass

        logger.error(f"[FALHA] Não foi possível baixar {object_name} após {self.max_retries} tentativas.")
        return None

    # -------------------------------
    # Listar objetos de um DocumentSource
    # -------------------------------
    def _list_objects_for_source(self, source: DocumentSource):
        """List all MinIO objects for a given document source."""
        prefix = f"{self.base_folder}/{source.folder_name}/"
        logger.info(f"[LIST] Listando objetos para: {prefix}")
        return self.client.list_objects(self.bucket_name, prefix=prefix, recursive=True)

    # -------------------------------
    # Executar ingestão completa
    # -------------------------------
    def ingest(self, sources: List[DocumentSource]):
        """Run ingestion for all enabled sources.

        Args:
            sources: Document sources to ingest.
        """
        logger.info(f"[START] Ingestão iniciada para bucket={self.bucket_name}, base_folder={self.base_folder}")
        tasks = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            for source in sources:
                if not source.enabled:
                    logger.info(f"[SKIP] DocumentSource desabilitado: {source.document_type}")
                    continue

                objects = self._list_objects_for_source(source)
                for obj in objects:
                    # Evita tentar baixar "pastas" vazias
                    if obj.is_dir:
                        continue
                    future = executor.submit(self._download_object, obj.object_name)
                    tasks.append(future)

            total = len(tasks)
            logger.info(f"[INFO] Total de arquivos enfileirados para download: {total}")

            completed = 0
            failed = 0
            for future in as_completed(tasks):
                try:
                    result = future.result()
                    if result is None:
                        failed += 1
                except Exception as e:
                    # Qualquer exceção inesperada de thread não derruba o processo
                    logger.error(f"[THREAD] Erro inesperado em download: {e}")
                    failed += 1
                finally:
                    completed += 1
                    if completed % 10 == 0 or completed == total:
                        logger.info(f"[PROGRESS] {completed}/{total} downloads concluídos")

        logger.info(f"[END] Ingestão finalizada. Falhas em {failed} arquivos de {total}.")

# ============================================================
# 4. FUNÇÃO DE ALTO NÍVEL (PARA main.py)
# ============================================================

def run_minio_ingestion() -> None:
    """Run the EXTRACT step (MinIO -> local folder).

    Reads MinIO configuration from environment variables.

    Required env vars:
        - MINIO_ENDPOINT
        - MINIO_ACCESS_KEY
        - MINIO_SECRET_KEY
    """
    endpoint = os.getenv("MINIO_ENDPOINT")
    access_key = os.getenv("MINIO_ACCESS_KEY")
    secret_key = os.getenv("MINIO_SECRET_KEY")
    bucket_name = os.getenv("MINIO_BUCKET_NAME", "data")
    base_folder = os.getenv("MINIO_BASE_FOLDER", "SKZ Oberle - Amostra DOCS")
    output_dir = os.getenv("DOWNLOAD_OUTPUT_DIR", "../data")
    secure_env = os.getenv("MINIO_SECURE", "false").lower()
    secure = secure_env in ("1", "true", "yes")

    if not endpoint or not access_key or not secret_key:
        logger.error("Variáveis de ambiente MINIO_ENDPOINT, MINIO_ACCESS_KEY e MINIO_SECRET_KEY são obrigatórias.")
        raise SystemExit(1)

    ingestor = MinioIngestor(
        endpoint=endpoint,
        access_key=access_key,
        secret_key=secret_key,
        bucket_name=bucket_name,
        base_folder=base_folder,
        output_dir=output_dir,
        secure=secure,
        max_workers=int(os.getenv("MINIO_MAX_WORKERS", 4)),
        max_retries=int(os.getenv("MINIO_MAX_RETRIES", 3)),
    )

    ingestor.ingest(DOCUMENT_SOURCES)


def main():
    run_minio_ingestion()


if __name__ == "__main__":
    main()  # pragma: no cover
