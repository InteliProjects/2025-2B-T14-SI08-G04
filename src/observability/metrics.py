from __future__ import annotations

import os
import time
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Generator, Optional

from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram
from prometheus_client.exposition import push_to_gateway


DEFAULT_BUCKETS_SECONDS = (
    0.05,
    0.1,
    0.25,
    0.5,
    1.0,
    2.5,
    5.0,
    10.0,
    30.0,
)


@dataclass(frozen=True)
class MetricsConfig:
    pushgateway_url: Optional[str]
    job: str
    orchestration: str

    @staticmethod
    def from_env(*, job: str, orchestration: str) -> "MetricsConfig":
        url = os.getenv("PUSHGATEWAY_URL")
        if url:
            url = url.strip()
        return MetricsConfig(pushgateway_url=url or None, job=job, orchestration=orchestration)


class PipelineMetrics:
    """Prometheus metrics for the DataAPP pipeline.

    Note on labels/cardinality:
    - Keep labels bounded: use only step names, status, orchestration.
    - Do not add run_id/user_id/filename as labels.
    """

    def __init__(self, registry: Optional[CollectorRegistry] = None) -> None:
        self.registry = registry or CollectorRegistry()

        self.pipeline_runs_total = Counter(
            "dataapp_pipeline_runs_total",
            "Total pipeline runs",
            labelnames=("orchestration", "status"),
            registry=self.registry,
        )

        self.pipeline_step_runs_total = Counter(
            "dataapp_pipeline_step_runs_total",
            "Total step executions",
            labelnames=("orchestration", "step", "status"),
            registry=self.registry,
        )

        self.pipeline_step_duration_seconds = Histogram(
            "dataapp_pipeline_step_duration_seconds",
            "Step duration in seconds",
            labelnames=("orchestration", "step"),
            buckets=DEFAULT_BUCKETS_SECONDS,
            registry=self.registry,
        )

        self.pipeline_active_steps = Gauge(
            "dataapp_pipeline_active_steps",
            "Number of steps currently executing",
            labelnames=("orchestration",),
            registry=self.registry,
        )

    @contextmanager
    def observe_step(self, *, orchestration: str, step: str) -> Generator[None, None, None]:
        start = time.perf_counter()
        self.pipeline_active_steps.labels(orchestration=orchestration).inc()
        try:
            yield
        except Exception:
            self.pipeline_step_runs_total.labels(
                orchestration=orchestration,
                step=step,
                status="error",
            ).inc()
            raise
        else:
            self.pipeline_step_runs_total.labels(
                orchestration=orchestration,
                step=step,
                status="success",
            ).inc()
        finally:
            elapsed = time.perf_counter() - start
            self.pipeline_step_duration_seconds.labels(orchestration=orchestration, step=step).observe(elapsed)
            self.pipeline_active_steps.labels(orchestration=orchestration).dec()

    def mark_pipeline_run(self, *, orchestration: str, status: str) -> None:
        self.pipeline_runs_total.labels(orchestration=orchestration, status=status).inc()


def push_metrics_if_configured(
    metrics: PipelineMetrics,
    *,
    config: MetricsConfig,
    grouping_key: Optional[dict[str, str]] = None,
) -> bool:
    """Push metrics to Pushgateway, if configured.

    Returns True if a push was attempted successfully, otherwise False.
    """

    if os.getenv("DISABLE_TELEMETRY", "").strip().lower() in {"1", "true", "yes"}:
        return False

    if not config.pushgateway_url:
        return False

    grouping = {"orchestration": config.orchestration}
    if grouping_key:
        grouping.update(grouping_key)

    push_to_gateway(config.pushgateway_url, job=config.job, registry=metrics.registry, grouping_key=grouping)
    return True
