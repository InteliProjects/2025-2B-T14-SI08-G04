import pytest

import src.extract.minio_ingestor as minio_ingestor


def test_run_minio_ingestion_exits_when_missing_env(monkeypatch):
    monkeypatch.delenv("MINIO_ENDPOINT", raising=False)
    monkeypatch.delenv("MINIO_ACCESS_KEY", raising=False)
    monkeypatch.delenv("MINIO_SECRET_KEY", raising=False)

    with pytest.raises(SystemExit) as exc:
        minio_ingestor.run_minio_ingestion()

    assert exc.value.code == 1


def test_run_minio_ingestion_builds_ingestor_from_env(monkeypatch, tmp_path):
    monkeypatch.setenv("MINIO_ENDPOINT", "host:9000")
    monkeypatch.setenv("MINIO_ACCESS_KEY", "ak")
    monkeypatch.setenv("MINIO_SECRET_KEY", "sk")
    monkeypatch.setenv("MINIO_BUCKET_NAME", "data")
    monkeypatch.setenv("MINIO_BASE_FOLDER", "BASE")
    monkeypatch.setenv("DOWNLOAD_OUTPUT_DIR", str(tmp_path))
    monkeypatch.setenv("MINIO_SECURE", "true")
    monkeypatch.setenv("MINIO_MAX_WORKERS", "2")
    monkeypatch.setenv("MINIO_MAX_RETRIES", "5")

    captured = {}

    class _FakeIngestor:
        def __init__(
            self,
            endpoint,
            access_key,
            secret_key,
            bucket_name,
            base_folder,
            output_dir,
            secure,
            max_workers,
            max_retries,
        ):
            captured.update(
                dict(
                    endpoint=endpoint,
                    access_key=access_key,
                    secret_key=secret_key,
                    bucket_name=bucket_name,
                    base_folder=base_folder,
                    output_dir=output_dir,
                    secure=secure,
                    max_workers=max_workers,
                    max_retries=max_retries,
                )
            )

        def ingest(self, sources):
            captured["sources_count"] = len(sources)

    monkeypatch.setattr(minio_ingestor, "MinioIngestor", _FakeIngestor)

    minio_ingestor.run_minio_ingestion()

    assert captured["endpoint"] == "host:9000"
    assert captured["secure"] is True
    assert captured["max_workers"] == 2
    assert captured["max_retries"] == 5
    assert captured["sources_count"] >= 1
