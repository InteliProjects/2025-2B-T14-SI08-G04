import os
import hashlib

import src.extract.minio_ingestor as minio_ingestor


class _FakeMinioClient:
    def __init__(self):
        self.calls = []

    def fget_object(self, bucket, object_name, local_path):
        self.calls.append((bucket, object_name, local_path))
        raise RuntimeError("should not be called in skip test")


def test_download_object_skips_existing_file(monkeypatch, tmp_path):
    fake = _FakeMinioClient()

    # Evita instanciar cliente real
    monkeypatch.setattr(minio_ingestor, "Minio", lambda *a, **k: fake)

    ing = minio_ingestor.MinioIngestor(
        endpoint="fake:9000",
        access_key="x",
        secret_key="y",
        bucket_name="data",
        base_folder="BASE",
        output_dir=str(tmp_path),
        secure=False,
        max_retries=2,
    )

    # Cria o arquivo local para ativar branch de SKIP
    local_file = tmp_path / "CADESP" / "a.pdf"
    local_file.parent.mkdir(parents=True, exist_ok=True)
    local_file.write_bytes(b"already")

    object_name = "BASE/CADESP/a.pdf"
    result = ing._download_object(object_name)

    assert os.path.normpath(result) == os.path.normpath(str(local_file))
    assert fake.calls == []


def test_download_object_retries_and_cleans_tmp_part(monkeypatch, tmp_path):
    class _FailingClient:
        def __init__(self):
            self.count = 0

        def fget_object(self, bucket, object_name, local_path):
            self.count += 1
            # Simula sobra de arquivo .part.minio
            part = local_path + ".part.minio"
            with open(part, "wb") as f:
                f.write(b"partial")
            raise Exception("download failed")

    client = _FailingClient()
    monkeypatch.setattr(minio_ingestor, "Minio", lambda *a, **k: client)

    ing = minio_ingestor.MinioIngestor(
        endpoint="fake:9000",
        access_key="x",
        secret_key="y",
        bucket_name="data",
        base_folder="BASE",
        output_dir=str(tmp_path),
        secure=False,
        max_retries=2,
    )

    object_name = "BASE/CADESP/missing.pdf"
    result = ing._download_object(object_name)

    assert result is None
    assert client.count == 2

    # tmp_part deve ter sido removido
    local_path = tmp_path / "CADESP" / "missing.pdf"
    assert not os.path.exists(str(local_path) + ".part.minio")


def test_calculate_file_hash_returns_none_when_missing(tmp_path):
    missing = tmp_path / "nope.bin"
    assert minio_ingestor.MinioIngestor._calculate_file_hash(str(missing)) is None


def test_calculate_file_hash_matches_sha256(tmp_path):
    p = tmp_path / "x.bin"
    p.write_bytes(b"abc")
    expected = hashlib.sha256(b"abc").hexdigest()
    assert minio_ingestor.MinioIngestor._calculate_file_hash(str(p)) == expected


def test_download_object_handles_silent_failure(monkeypatch, tmp_path):
    class _SilentClient:
        def __init__(self):
            self.calls = 0

        def fget_object(self, bucket, object_name, local_path):
            self.calls += 1
            # não cria arquivo; simula falha silenciosa
            return None

    client = _SilentClient()
    monkeypatch.setattr(minio_ingestor, "Minio", lambda *a, **k: client)

    ing = minio_ingestor.MinioIngestor(
        endpoint="fake:9000",
        access_key="x",
        secret_key="y",
        bucket_name="data",
        base_folder="BASE",
        output_dir=str(tmp_path),
        secure=False,
        max_retries=2,
    )

    result = ing._download_object("BASE/CADESP/silent.pdf")
    assert result is None
    assert client.calls == 2


def test_download_object_handles_s3error(monkeypatch, tmp_path):
    class _FakeS3Error(Exception):
        pass

    class _S3Client:
        def fget_object(self, bucket, object_name, local_path):
            raise _FakeS3Error("boom")

    monkeypatch.setattr(minio_ingestor, "S3Error", _FakeS3Error)
    monkeypatch.setattr(minio_ingestor, "Minio", lambda *a, **k: _S3Client())

    ing = minio_ingestor.MinioIngestor(
        endpoint="fake:9000",
        access_key="x",
        secret_key="y",
        bucket_name="data",
        base_folder="BASE",
        output_dir=str(tmp_path),
        secure=False,
        max_retries=1,
    )

    assert ing._download_object("BASE/CADESP/s3.pdf") is None
