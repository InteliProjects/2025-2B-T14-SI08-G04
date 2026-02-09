import src.extract.minio_ingestor as minio_ingestor


class _Obj:
    def __init__(self, object_name: str, is_dir: bool = False):
        self.object_name = object_name
        self.is_dir = is_dir


def test_ingest_skips_disabled_source_and_downloads(monkeypatch, tmp_path):
    ing = minio_ingestor.MinioIngestor(
        endpoint="fake:9000",
        access_key="x",
        secret_key="y",
        bucket_name="data",
        base_folder="BASE",
        output_dir=str(tmp_path),
        secure=False,
        max_workers=1,
        max_retries=1,
    )

    # Não queremos tocar no client real
    ing.client = object()

    downloaded = []

    def _list_objects_for_source(source):
        return [
            _Obj(f"BASE/{source.folder_name}/a.pdf"),
            _Obj(f"BASE/{source.folder_name}/sub", is_dir=True),
        ]

    def _download_object(name):
        downloaded.append(name)
        return "ok"

    monkeypatch.setattr(ing, "_list_objects_for_source", _list_objects_for_source)
    monkeypatch.setattr(ing, "_download_object", _download_object)

    sources = [
        minio_ingestor.DocumentSource("CADESP", "CADESP", enabled=True),
        minio_ingestor.DocumentSource("CRC", "CRC", enabled=False),
    ]

    ing.ingest(sources)

    assert downloaded == ["BASE/CADESP/a.pdf"]


def test_ingest_with_all_sources_disabled_creates_no_tasks(monkeypatch, tmp_path):
    ing = minio_ingestor.MinioIngestor(
        endpoint="fake:9000",
        access_key="x",
        secret_key="y",
        bucket_name="data",
        base_folder="BASE",
        output_dir=str(tmp_path),
        secure=False,
        max_workers=1,
        max_retries=1,
    )

    ing.client = object()

    called = {"listed": 0}

    def _list_objects_for_source(source):
        called["listed"] += 1
        return [_Obj(f"BASE/{source.folder_name}/a.pdf")]

    monkeypatch.setattr(ing, "_list_objects_for_source", _list_objects_for_source)

    sources = [minio_ingestor.DocumentSource("CADESP", "CADESP", enabled=False)]
    ing.ingest(sources)

    assert called["listed"] == 0


def test_ingest_counts_failed_when_download_raises(monkeypatch, tmp_path):
    ing = minio_ingestor.MinioIngestor(
        endpoint="fake:9000",
        access_key="x",
        secret_key="y",
        bucket_name="data",
        base_folder="BASE",
        output_dir=str(tmp_path),
        secure=False,
        max_workers=1,
        max_retries=1,
    )

    ing.client = object()

    def _list_objects_for_source(source):
        return [_Obj(f"BASE/{source.folder_name}/a.pdf")]

    def _download_object(name):
        raise RuntimeError("boom")

    monkeypatch.setattr(ing, "_list_objects_for_source", _list_objects_for_source)
    monkeypatch.setattr(ing, "_download_object", _download_object)

    sources = [minio_ingestor.DocumentSource("CADESP", "CADESP", enabled=True)]
    ing.ingest(sources)
