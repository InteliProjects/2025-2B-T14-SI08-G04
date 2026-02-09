import os
from unittest.mock import Mock

import pytest

from src.observability.metrics import MetricsConfig, PipelineMetrics, push_metrics_if_configured


def test_observe_step_records_success() -> None:
    metrics = PipelineMetrics()

    with metrics.observe_step(orchestration="cli", step="extract_minio"):
        pass

    # If it got here without raising, the metric calls didn't error.


def test_observe_step_records_error() -> None:
    metrics = PipelineMetrics()

    with pytest.raises(RuntimeError):
        with metrics.observe_step(orchestration="cli", step="extract_minio"):
            raise RuntimeError("boom")


def test_push_metrics_skips_when_not_configured(monkeypatch) -> None:
    metrics = PipelineMetrics()

    monkeypatch.delenv("PUSHGATEWAY_URL", raising=False)
    cfg = MetricsConfig.from_env(job="dataapp_pipeline", orchestration="cli")

    assert push_metrics_if_configured(metrics, config=cfg) is False


def test_push_metrics_calls_pushgateway_when_configured(monkeypatch) -> None:
    metrics = PipelineMetrics()

    calls = []

    def _fake_push_to_gateway(url, job, registry, grouping_key=None):
        calls.append({"url": url, "job": job, "grouping_key": grouping_key})

    monkeypatch.setenv("PUSHGATEWAY_URL", "http://pushgateway:9091")
    monkeypatch.setattr("src.observability.metrics.push_to_gateway", _fake_push_to_gateway)

    cfg = MetricsConfig.from_env(job="dataapp_pipeline", orchestration="cli")

    assert push_metrics_if_configured(metrics, config=cfg, grouping_key={"step": "extract_minio"}) is True
    assert calls[0]["url"] == "http://pushgateway:9091"
    assert calls[0]["job"] == "dataapp_pipeline"
    assert calls[0]["grouping_key"]["orchestration"] == "cli"
    assert calls[0]["grouping_key"]["step"] == "extract_minio"


def test_pipeline_run_pushes_when_env_set(monkeypatch) -> None:
    import src.main

    monkeypatch.setenv("PUSHGATEWAY_URL", "http://pushgateway:9091")
    monkeypatch.setenv("DATAAPP_ORCHESTRATION", "cli")

    fake_push = Mock()
    monkeypatch.setattr("src.observability.metrics.push_to_gateway", fake_push)

    monkeypatch.setattr(src.main, "run_minio_ingestion", Mock())
    monkeypatch.setattr(src.main, "run_pdf_text", Mock())
    monkeypatch.setattr(src.main, "run_llm_extraction", Mock())
    monkeypatch.setattr(src.main, "run_init_db", Mock())
    monkeypatch.setattr(src.main, "run_init_views", Mock())
    monkeypatch.setattr(src.main, "run_load_from_json", Mock())

    src.main.run_full_pipeline()

    assert fake_push.called
