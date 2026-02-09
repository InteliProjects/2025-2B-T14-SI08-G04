# Sprint 5 — Tests and 90% Coverage (statement, offline-first)

# 1. Context and Motivation

&emsp;This project includes a multi-step **data pipeline** (download documents, extract text from PDFs, extract structured fields via an LLM, and load results into the warehouse). Several stages depend on external services (e.g., MinIO, an LLM provider, and ClickHouse). When those services are unavailable, development can become blocked.

&emsp;For Sprint 5, the goal was twofold:

- Provide a reliable **offline-first** unit test suite that runs without internet or external services.
- Enforce a minimum **90% statement/line coverage** on the most relevant parts of the pipeline.

# 2. Testing Strategy

## 2.1 Offline-first unit tests

&emsp;Unit tests validate our own business logic in isolation. External dependencies are replaced with **mocks/fakes** so tests remain deterministic and fast.

This approach was selected because:

- `python -m pytest` must run on any machine at any time.
- External services may be down, slow, or inconsistent.
- Coverage should reflect the quality of **the code**, not the reliability of the network.

## 2.2 Unit vs Integration

| Type            | Purpose                             | When to use                                | In this project                    |
| --------------- | ----------------------------------- | ------------------------------------------ | ---------------------------------- |
| **Unit**        | Test a function/module in isolation | Daily development and refactoring          | Default (offline-first)            |
| **Integration** | Test using real services            | When validating the end-to-end environment | Optional (marked as `integration`) |

# 3. What is Covered (Business perspective)

&emsp;The test suite prioritizes the critical execution path that must not regress:

- **MinIO ingestion (extract):** avoid re-downloading existing files, handle retries and errors, ignore directories, skip disabled sources.
- **PDF → text (transform):** extract native text when available; fall back to OCR when needed (simulated in unit tests).
- **Text → JSON (LLM transform):** parse responses, handle JSON wrapped in code fences, maintain incremental cache.
- **Warehouse load (load/ETL):** normalize keys, parse dates, avoid duplicates, and remain independent from a real database in unit tests.
- **Views and seeds:** ensure view SQL is generated and seeds remain incremental.
- **Frontend config:** parse `DATABASE_URL` and apply env overrides without `.env` interference.

# 4. How to Run

## 4.1 Unit tests (default)

&emsp;Runs offline-first unit tests (integration excluded) and enforces coverage:

`python -m pytest`

Expected output includes: `Required test coverage of 90% reached`.

## 4.2 Integration tests (optional)

&emsp;Tip: unit tests enforce the coverage gate by default. For integration, use `--no-cov` so the run focuses on real connectivity/service behavior.

&emsp;Run integration only:

`python -m pytest -m integration --no-cov`

&emsp;Run everything (unit + integration):

`python -m pytest -m "integration or not integration"`

Note: integration tests depend on environment variables and running services (MinIO/LLM/DB) and may fail if the local stack is not available.

# 5. Test Locations

- `tests/conftest.py`: shared fixtures and safe defaults (e.g., isolate `DOWNLOAD_OUTPUT_DIR` using `tmp_path`).
- `tests/unit/`: offline-first unit tests (default selection).
- `tests/integration/`: optional integration tests (service-dependent).

# 6. What Was Changed

## 6.1 Test configuration and coverage gates

- [pyproject.toml](../../pyproject.toml)

  - Added `project.optional-dependencies.test` with `pytest` and `pytest-cov`.
  - Added pytest configuration under `[tool.pytest.ini_options]`:
    - `integration` marker
    - Default `addopts`: `--cov=src --cov-report=term-missing --cov-fail-under=90 -m 'not integration'`

- [requirements.txt](../../requirements.txt)

  - Added `pytest` and `pytest-cov` for convenient local execution.

- [.coveragerc](../../.coveragerc)

  - `source = src` and `branch = False` (statement/line coverage).
  - `omit` excludes outputs and legacy/duplicate modules not executed by the current entrypoint:
    - `src/json_extractor_output/*`
    - `src/notebooks/*`
    - `src/extract/extract.py`
    - `src/transform/transform.py`
    - `src/load/load.py`

## 6.2 Enabling offline imports for LLM module

- [src/transform/llm_extractor.py](../../src/transform/llm_extractor.py)

  - Before: importing the module failed if `LLM_API_KEY`/`LLM_MODEL` were missing.
  - Now: LLM config is validated only at runtime (`_require_llm_config()` / `_get_llm_client()`), enabling offline unit tests for helper functions.

## 6.3 Unit vs integration separation

- [tests/integration/test_happy_paths.py](../../tests/integration/test_happy_paths.py)
- [tests/integration/test_sad_paths.py](../../tests/integration/test_sad_paths.py)

Both are marked as `pytest.mark.integration` so they do not run by default.

- [tests/conftest.py](../../tests/conftest.py)

  - Safe defaults for offline execution (e.g., `DOWNLOAD_OUTPUT_DIR` redirected to `tmp_path`).

# 7. Unit Tests (offline-first) — by file

| File                                                                                                     | Area          | Main target                                                         | What it validates                                                                           | Strategy (offline)                                   |
| -------------------------------------------------------------------------------------------------------- | ------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| [tests/unit/test_entrypoints_smoke.py](../../tests/unit/test_entrypoints_smoke.py)                       | Smoke         | entrypoints (`main()`/wrappers)                                     | Imports/entrypoints do not crash and call top-level functions                               | `monkeypatch` + simple stubs                         |
| [tests/unit/test_main_pipeline.py](../../tests/unit/test_main_pipeline.py)                               | Orchestration | `src.main.run_full_pipeline()`                                      | Step ordering (extract → pdf → llm → init db → views → load)                                | `monkeypatch` + `Mock`                               |
| [tests/unit/test_minio_ingestor.py](../../tests/unit/test_minio_ingestor.py)                             | Extract       | `MinioIngestor._download_object()`                                  | Skip if file exists; retry + cleanup `.part.minio`                                          | Fake MinIO client                                    |
| [tests/unit/test_minio_ingest_orchestration.py](../../tests/unit/test_minio_ingest_orchestration.py)     | Extract       | `MinioIngestor.ingest()`                                            | Skip disabled sources; ignore `is_dir=True` objects                                         | Stub `_list_objects_for_source` + `_download_object` |
| [tests/unit/test_minio_run_ingestion_env.py](../../tests/unit/test_minio_run_ingestion_env.py)           | Extract       | `run_minio_ingestion()`                                             | Fails on missing env; parses `MINIO_SECURE`, workers, retries                               | `monkeypatch.setenv` + replace `MinioIngestor`       |
| [tests/unit/test_pdf_to_text.py](../../tests/unit/test_pdf_to_text.py)                                   | Transform     | `PdfTextExtractor`                                                  | OCR heuristic; native extraction; OCR path without real toolchain                           | Synthetic PDF + `monkeypatch` OCR                    |
| [tests/unit/test_pdf_find_and_process_all.py](../../tests/unit/test_pdf_find_and_process_all.py)         | Transform     | `find_pdf_files()` / `process_all_pdfs()`                           | Folder discovery; batch processing; writes `.txt` outputs                                   | Synthetic PDFs + local execution                     |
| [tests/unit/test_pdf_to_text_more_coverage.py](../../tests/unit/test_pdf_to_text_more_coverage.py)       | Transform     | extra branches in `pdf_to_text`                                     | Garbage text; placeholders; `native+ocr_fallback`; exceptions; `run_pdf_text()`             | `monkeypatch` + fakes/stubs                          |
| [tests/unit/test_llm_extractor.py](../../tests/unit/test_llm_extractor.py)                               | Transform     | `clean_llm_json_response()` / `llm_extract_from_txt()`              | JSON with fences; cache/items generation                                                    | Mock `call_llm_api`; redirect paths to `tmp_path`    |
| [tests/unit/test_llm_extractor_cache_and_type.py](../../tests/unit/test_llm_extractor_cache_and_type.py) | Transform     | `load_cache()` / `save_cache()` / `infer_document_type_from_path()` | Empty cache when missing; roundtrip; inference by folder                                    | `tmp_path` + direct asserts                          |
| [tests/unit/test_llm_extractor_more_coverage.py](../../tests/unit/test_llm_extractor_more_coverage.py)   | Transform     | extra branches in `llm_extractor`                                   | Missing config, invalid cache, LLM retry, client caching, parsing branches                  | Fake `google.generativeai` module                    |
| [tests/unit/test_warehouse_etl_helpers.py](../../tests/unit/test_warehouse_etl_helpers.py)               | Load          | ETL helpers                                                         | Key normalization; BR date parsing; value sanitization                                      | Pure tests (no mocks)                                |
| [tests/unit/test_warehouse_etl_load_offline.py](../../tests/unit/test_warehouse_etl_load_offline.py)     | Load          | `load_data_from_json()`                                             | Offline inserts with fake session/models; skip unknown doc_type; dedupe by (file, doc_type) | `FakeSession`/`FakeModels` + `monkeypatch`           |
| [tests/unit/test_warehouse_models_seed.py](../../tests/unit/test_warehouse_models_seed.py)               | Load          | `uuid_str()` / `seed_document_types()`                              | UUID generation; incremental seeding from plan                                              | `FakeSession` + plan `monkeypatch`                   |
| [tests/unit/test_warehouse_views_offline.py](../../tests/unit/test_warehouse_views_offline.py)           | Load          | `create_views()`                                                    | Generates expected SQL without a real DB                                                    | Fake engine/conn capturing `execute()`               |
| [tests/unit/test_frontend_config.py](../../tests/unit/test_frontend_config.py)                           | Frontend      | `_parse_database_url()` + env overrides                             | Parses `DATABASE_URL`; env overrides; avoids `.env` interference                            | `monkeypatch` + disable `load_dotenv`                |

# 8. Integration Tests — by file

&emsp;Important: files under `tests/integration/` were adjusted to avoid side-effects at import time (e.g., `load_dotenv()`), so they do not interfere with unit test runs.

| File                                                                                   | What it validates                                                                | Prerequisites (env/services)                                                                                    |
| -------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| [tests/integration/test_connectivity.py](../../tests/integration/test_connectivity.py) | Smoke connectivity for MinIO + ClickHouse, plus isolated test DB init + insert   | `MINIO_*`, `DATABASE_URL` + services running                                                                    |
| [tests/integration/test_happy_paths.py](../../tests/integration/test_happy_paths.py)   | Real MinIO; PDF→TXT; real LLM                                                    | `MINIO_*`, `LLM_API_KEY`, `LLM_MODEL` + services running                                                        |
| [tests/integration/test_sad_paths.py](../../tests/integration/test_sad_paths.py)       | Expected failures (missing MinIO object; corrupted PDF; invalid LLM; invalid DB) | Services/env vars (negative LLM/DB tests are opt-in via `RUN_LLM_NEGATIVE_TESTS=1` / `RUN_DB_NEGATIVE_TESTS=1`) |

# 9. Result

- `python -m pytest` runs offline-first unit tests and enforces the coverage gate.
- Current statement/line coverage: **92.77%** (required: 90%).