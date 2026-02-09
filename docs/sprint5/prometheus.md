# Sprint 5 — Observability and Telemetry (Prometheus)

# 1. Context and Motivation

&emsp;This sprint adds **production-grade telemetry** to the DataAPP pipeline in order to answer operational questions such as:

- Is the pipeline running successfully or failing?
- Which step is currently the slowest?
- Where are errors concentrated, and how often do they happen?

&emsp;In this repository, the pipeline is primarily **batch/ETL** (it starts, runs, and finishes). Because of that execution profile, we focused on **metrics** (Prometheus) as the main observability signal.

&emsp;For completeness, observability is usually described as:

- **Metrics**: aggregated numeric signals (counts, rates, durations) used for monitoring and alerting.
- **Logs**: high-detail discrete events used for debugging.
- **Traces**: end-to-end execution paths (more relevant in request-based systems).

# 2. Observability Architecture (Pull vs Push)

&emsp;Prometheus uses a **pull** model: it collects metrics by scraping HTTP endpoints (commonly `/metrics`). That is ideal for long-running services.

&emsp;However, our pipeline is a **short-lived job** and does not remain available long enough to expose a stable `/metrics` endpoint. For that reason, we use two complementary strategies:

1. **Pipeline (CLI/Docker/Airflow DAG) → Pushgateway (push)**

   - The pipeline pushes metrics to the Pushgateway at the end of each step.
   - Prometheus scrapes the Pushgateway.

2. **Airflow → StatsD → statsd-exporter → Prometheus (pull)**

   - Airflow emits internal metrics via StatsD (UDP).
   - `statsd-exporter` exposes those metrics via HTTP (`/metrics`).
   - Prometheus scrapes the exporter.

&emsp;Operationally, verification is straightforward:

- Pushgateway confirms whether the job **successfully pushed** telemetry.
- Prometheus Targets confirm whether Prometheus is **scraping** Pushgateway and `statsd-exporter`.

# 3. What Was Instrumented

## 3.1 Pipeline metrics

&emsp;Custom pipeline metrics:

- `dataapp_pipeline_runs_total{orchestration,status}`
- `dataapp_pipeline_step_runs_total{orchestration,step,status}`
- `dataapp_pipeline_step_duration_seconds_bucket{orchestration,step,...}` (histogram)
- `dataapp_pipeline_active_steps{orchestration}`

&emsp;Label design (explicitly kept low-cardinality):

- `orchestration`: `cli`, `docker`, `airflow`
- `step`: one of the fixed pipeline steps
- `status`: `success` or `error`

## 3.2 Airflow metrics

&emsp;In addition to Airflow’s native StatsD metrics (scraped via `statsd-exporter`), the DAG also pushes **the same pipeline metrics** to the Pushgateway at the end of each task.

# 4. How to Run

## 4.1 Recommended (one command)

&emsp;Bring up Observability + Airflow and run the pipeline via Docker with telemetry enabled:

`./scripts/run-all.cmd`

## 4.2 Services only

&emsp;Bring up Airflow + Observability without running the pipeline automatically:

`./scripts/up-all.cmd`

## 4.3 Manual Docker Compose

&emsp;Observability stack only:

`docker compose -f docker-compose-observability.yml up`

&emsp;Airflow + Observability:

`docker compose -f docker-compose-airflow.yml -f docker-compose-observability.yml up`

# 5. Service URLs

- Prometheus: `http://localhost:9090`
- Pushgateway: `http://localhost:9091`
- Grafana: `http://localhost:3000` (default: `admin` / `admin`)

# 6. Verification (Evidence)

## 6.1 Pushgateway — confirm the job exists

&emsp;Open `http://localhost:9091` and locate the pipeline job (`dataapp_pipeline`).

<div align="center">
<sub>Figure 1 - Pipeline job and metrics in Pushgateway</sub>
<img src="../../assets/telemetry/job_in_Pushgateway.png" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>

## 6.2 Prometheus Targets — confirm scraping is UP

&emsp;Open `http://localhost:9090/targets` and verify that these targets are `UP`:

- `pushgateway`
- `statsd_exporter`

<div align="center">
<sub>Figure 2 - Prometheus Targets scraping Pushgateway and statsd-exporter</sub>
<img src="../../assets/telemetry/prometheus_targets.png" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>

## 6.3 PromQL quick checks

&emsp;In Prometheus (`http://localhost:9090`), run:

```promql
dataapp_pipeline_runs_total
```

```promql
sum by (step, status) (dataapp_pipeline_step_runs_total)
```

# 7. PromQL Examples

## 7.1 Pipeline success ratio (last 5 minutes)

```promql
sum(rate(dataapp_pipeline_runs_total{status="success"}[5m]))
/
sum(rate(dataapp_pipeline_runs_total[5m]))
```

## 7.2 P95 duration for a step (last 10 minutes)

Replace the `step` label as needed:

```promql
histogram_quantile(
  0.95,
  sum by (le) (
    rate(dataapp_pipeline_step_duration_seconds_bucket{step="transform_llm_extraction"}[10m])
  )
)
```

## 7.3 Error rate per step (last 15 minutes)

```promql
sum by (step) (rate(dataapp_pipeline_step_runs_total{status="error"}[15m]))
```

# 8. Configuration (Environment Variables)

- `PUSHGATEWAY_URL`: when set, the pipeline pushes metrics (example: `http://pushgateway:9091` inside Docker).
- `DATAAPP_ORCHESTRATION`: execution label (`cli`, `docker`, `airflow`).
- `DISABLE_TELEMETRY`: if `true`/`1`, disables telemetry.

# 9. Cardinality Guidelines (Prometheus)

&emsp;Prometheus performance degrades quickly with unbounded label values. For that reason, this project avoids labels such as:

- `file_name`, `document_id`, `run_id`, `user_id`

&emsp;If that level of detail is required, it should live in logs (or traces, if/when tracing becomes relevant).

# 10. Implementation References

- [src/observability/metrics.py](../../src/observability/metrics.py): metrics registry (`PipelineMetrics`) and optional Pushgateway integration.
- [src/main.py](../../src/main.py): pipeline instrumentation across all steps.
- [airflow/dags/dataapp_full_pipeline.py](../../airflow/dags/dataapp_full_pipeline.py): task-level instrumentation and optional Pushgateway pushes.
- [docker-compose-observability.yml](../../docker-compose-observability.yml): Prometheus + Grafana + Pushgateway + statsd-exporter.

# 11. Testing

&emsp;Unit tests validate that:

- Instrumentation (`observe_step`) does not break the pipeline execution.
- Push is optional (no failure if `PUSHGATEWAY_URL` is not configured).
- When configured, the code invokes `push_to_gateway`.

Run:

`python -m pytest`

# 12. Troubleshooting

- **Pushgateway is empty**: the pipeline did not push metrics (check `PUSHGATEWAY_URL` and confirm the pipeline actually ran).
- **Targets are DOWN** (`/targets`): Prometheus cannot reach Pushgateway or `statsd-exporter` (containers/network). Start the stack via `./scripts/up-all.cmd`.
- **Metric exists but graphs look “flat”**: start with a raw query first (`dataapp_pipeline_runs_total`). Functions like `rate()` require a time window and enough samples.
- **Pipeline stalls due to LLM quota (HTTP 429)**: metrics are pushed per step, so previous steps should still be visible in Pushgateway.
