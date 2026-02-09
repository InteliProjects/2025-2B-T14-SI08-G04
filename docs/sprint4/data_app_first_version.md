# DataAPP — Architecture and Pipeline Documentation

# 1. Context and Motivation

During the previous development cycles, all document processing activities (PDF parsing, OCR, text extraction, structuring, and loading) were executed in Jupyter notebooks located in `src/notebooks/`. While notebooks are appropriate for experimentation and exploratory analysis, they are not suitable for a production-oriented data pipeline.

Several limitations emerged:

- Manual and non-deterministic execution.
- Limited scalability and lack of parallelism.
- Difficulty in implementing robust logging, retries, and monitoring.
- Strong dependence on local environments and absolute file paths.
- Challenges in integrating external orchestrators such as Airflow.
- Absence of modularity across processing stages.

To address these issues, this sprint introduces an automated and modular ETL pipeline designed according to industry standards. The transition provides reproducibility, maintainability, and full automation of Extract → Transform → Load processes. It also enables orchestration, monitoring, and scheduled execution through Docker and Apache Airflow.


# 2. Architectural Overview

The pipeline follows a layered architecture composed of six functional domains:

1. Data Source Layer  
2. Extract Layer  
3. Transform Layer  
4. Load Layer  
5. Orchestration Layer  
6. Application Layer (reserved for the UI team)

This structure separates concerns, ensures clarity of responsibilities, and supports scalability and maintainability.

<div align="center">
<sub>Figure 1 - Data App Architecture</sub>
<img src="../../assets/dataapp_diagram.png" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>


# 3. Project Structure

```text
/2025-2B-T14-SI08-G04
│
├── airflow/
│   ├── dags/dataapp_full_pipeline.py
│   ├── airflow.cfg, airflow.db, webserver_config.py
│
├── assets/
├── data/
├── docs/
│
├── src/
│   ├── main.py
│   │
│   ├── extract/
│   │   └── minio_ingestor.py
│   │
│   ├── transform/
│   │   ├── pdf_to_text.py
│   │   └── llm_extractor.py
│   │
│   ├── load/
│   │   ├── warehouse_models.py
│   │   ├── warehouse_etl.py
│   │   └── warehouse_views.py
│   │
│   ├── json_extractor_output/data.json
│   ├── prompts/extractor_prompt_granular.md
│   ├── notebooks/
│   └── plan.json
│
├── tests/
│
├── docker-compose.yml
├── docker-compose-airflow.yml
├── Dockerfile
│
├── .env
├── pyproject.toml
└── requirements.txt
```
Each directory and file has a specific role in the pipeline and is described in the following sections.

# 4. Detailed Description of Architecture Layers

## 4.1 Data Source Layer

The pipeline begins with a MinIO object storage service that contains all raw documents. MinIO was selected because it provides an S3-compatible interface, which enables scalable and cloud-aligned ingestion workflows without depending on external cloud providers. The structure of the buckets and folders is preserved throughout the extract phase, supporting deterministic mapping between file locations and document types. This ensures that documents remain fully traceable across all pipeline stages.

<div align="center">
<sub>Figure 2 - Data Source Layer</sub>

<img src="../../assets/data_source_layer.png" width="50%" >

<sup>Source: Material produced by the authors (2025)</sup>
</div>

## 4.2 Extract Layer

**File:** `src/extract/minio_ingestor.py`

This component establishes the connection to MinIO, lists documents by prefix, and downloads them into the local `data/` directory. Parallel downloading is used to reduce overall processing time, and the design ensures consistent handling of retries, partial file failures, and directory preservation.

The choice of using the MinIO Python SDK (rather than ad-hoc HTTP requests) provides operational stability and consistent behavior when handling large volumes of files. Maintaining the folder hierarchy during extraction is essential, as it supports automated inference of document types in later stages and simplifies the organization of downstream transformations.

<div align="center">
<sub>Figure 3 - Extract Layer</sub>

<img src="../../assets/extract_layer.png" width="50%" >

<sup>Source: Material produced by the authors (2025)</sup>
</div>


## 4.3 Transform Layer

The transform phase prepares unstructured documents for structured analytical storage. It is composed of two sequential steps: conversion of PDFs into text and subsequent extraction of structured fields using a language model.

<div align="center">
<sub>Figure 4 - Transform Layer</sub>

<img src="../../assets/transform_layer.png" width="70%" >

<sup>Source: Material produced by the authors (2025)</sup>
</div>

### 4.3.1 PDF to Text Conversion  
**File:** `src/transform/pdf_to_text.py`

This module reads each PDF using PyMuPDF, a library known for its performance and accurate extraction of embedded digital text. For documents that lack extractable text or exhibit characteristics of scanned images, Tesseract OCR is applied. A set of heuristics (text density, presence of non-printable characters, and ratio of “garbled” content) determines when OCR should be used.

Parallel processing is employed to accelerate conversion across large sets of PDFs. This design choice not only improves throughput but also ensures that both digital and scanned documents are reliably converted for downstream processing.

### 4.3.2 LLM-Based Structured Extraction  
**File:** `src/transform/llm_extractor.py`

Once text files are generated, this module applies a structured extraction pipeline. Document types are inferred from their directory paths, and extraction requirements are loaded dynamically from `plan.json`, enabling support for heterogeneous document structures without modifying the underlying code.

The system constructs prompts using predefined templates and invokes a configurable LLM. The output is cleaned, validated, and appended to an incremental JSON repository (`json_extractor_output/data.json`). This approach allows flexible schema evolution, handles unstructured text robustly, and simplifies the definition of new document types.


## 4.4 Load Layer (Data Warehouse)

The load phase organizes processed information into a dimensional model suitable for analytical querying. ClickHouse is used as the storage engine due to its performant columnar architecture and ability to store semi-structured data efficiently through `Map(String, String)` fields.

<div align="center">
<sub>Figure 5 - Load Layer</sub>

<img src="../../assets/load_layer.png" width="70%" >

<sup>Source: Material produced by the authors (2025)</sup>
</div>

### 4.4.1 Schema and Table Definition  
**File:** `src/load/warehouse_models.py`

This module defines the tables composing the Data Warehouse: client, document type, time, and file dimensions, and a fact table for processed documents. SQLAlchemy is used to generate and manage schema creation, which improves maintainability and abstracts differences between execution environments.

The document type dimension is automatically populated from `plan.json`, ensuring direct alignment between extraction logic and analytical representation.

### 4.4.2 ETL Loading into ClickHouse  
**File:** `src/load/warehouse_etl.py`

This module loads structured JSON records into ClickHouse. It applies normalization to field names, performs multi-format date parsing, and converts values into a consistent string-based representation suitable for ClickHouse maps.

Dimensions are populated with “get-or-create” semantics to maintain referential integrity, and idempotent loading ensures that repeated pipeline executions do not generate duplicate entries. These design patterns support long-term scalability and stable analytical behavior.

### 4.4.3 Data Cube View Construction  
**File:** `src/load/warehouse_views.py`

This module creates analytical views that abstract underlying schema complexity. Separate views are provided for each dimension, as well as a consolidated view that joins facts and dimensions into an enriched, analytics-ready structure.

The use of views allows the frontend to consume stable and simplified SQL interfaces, regardless of future schema changes within the warehouse.


## 4.5 Orchestration Layer

<div align="center">
<sub>Figure 6 - Orchestration Layer</sub>

<img src="../../assets/orchestration_layer.png" width="70%" >

<sup>Source: Material produced by the authors (2025)</sup>
</div>

The orchestration layer coordinates and automates execution of the pipeline. A command-line entry point (`run_full_pipeline()` in `src/main.py`) enables full execution of the ETL locally or inside Docker.

Docker is used to enforce a consistent runtime environment, ensuring that all dependencies, such as PyMuPDF, Tesseract OCR, and LLM clients, behave identically across machines.

For automated scheduling and monitoring, Apache Airflow is employed. Airflow was chosen because it is the industry standard for ETL orchestration, offering automatic retries, dependency management, detailed execution logs, and a graphical interface for monitoring pipeline health. The DAG defines six sequential tasks corresponding directly to the pipeline stages, allowing the system to maintain reliable daily updates.


## 4.6 Application Layer

The application layer provides the user-facing interface of the DataAPP and is responsible for consuming, filtering, and presenting the analytical data stored in the Data Cube.  
It is implemented using Streamlit and organized as a multi-page structure with three functional modules: *Executive Report*, *Client Analysis*, and *Data Explorer*.

Each module interacts directly with ClickHouse through the utility functions defined in `utils/db.py` and parameterized SQL statements in `utils/queries.py`.  
This design ensures that all visualizations, tables, and metrics are always synchronized with the latest state of the Data Warehouse.

### 4.6.1 Data Integration and Query Execution  
All application pages query the analytical views created in the Load Layer, primarily:

- `vw_fact_document`
- `vw_dim_client`
- `vw_dim_document_type`
- `vw_dim_time`
- `vw_dim_file`

Queries are executed through the `run_query()` function, which establishes a cached ClickHouse client, performs input sanitization, and retrieves results as pandas DataFrames.  
This mechanism provides low-latency access to the Data Cube and ensures consistent behavior across all interface components.

### 4.6.2 Filtering Logic and Dynamic Updates  
Interactive filtering is supported across the application and implemented using Streamlit widgets:

- **Client selection** in the *Client Analysis* module dynamically updates document breakdowns, charts, and metadata queries.
- **Document selection** enables detailed inspection of extracted fields (EAV model).
- **Advanced Search** allows free-text queries across unstructured and structured fields, filtering results in real time.
- **Global dashboards** in *Executive Report* refresh automatically based on the latest aggregated values from the views.

No data is cached outside the ClickHouse client, ensuring that every interaction triggers a live query and reflects the most recent output of the automated pipeline.

### 4.6.3 Functional Overview of Application Modules

**Executive Report**  
Provides a strategic, high-level view for decision-makers, including KPIs, completeness metrics, document portfolio mix, and top client activity. All analytics are computed directly from `vw_fact_document` and dimension joins.

**Client Analysis**  
Allows detailed exploration of individual clients, including document distributions, temporal patterns, and extracted metadata. Filtering by client updates all components through parameterized queries.

**Data Explorer**  
Offers broad access to processed records, dimension tables, and an advanced search mechanism over extracted fields. This module demonstrates full integration with the dimensional model and supports auditability and transparency.

### 4.6.4 Technology and Design Rationale  
Streamlit was selected as the application framework because it provides rapid development, a consistent layout for analytical interfaces, and native support for interactive widgets. Combined with ClickHouse as an OLAP engine, the application achieves real-time responsiveness even over large datasets.

The decision to query Data Cube views directly ensures stability and reduces coupling between the interface and schema details.  
Any future modification in fact or dimension structures does not affect the frontend, as long as the views remain consistent.


<div align="center">
<sub>Figure 7 - Application Layer</sub>

<img src="../../assets/application_layer.png" width="50%">

<sup>Source: Material produced by the authors (2025)</sup>
</div>



# 5. Executing the Pipeline Locally

The DataAPP pipeline can be executed in two distinct ways without relying on Airflow:  
1. Directly through a Python virtual environment using the CLI.  
2. Through Docker, which provides a standardized and fully isolated runtime environment.

Both approaches run the complete ETL sequence and generate the final structured data and Data Warehouse views.

Before running the pipeline locally, the project requires a properly configured `.env` file.  
At a minimum, the following environment variables must be defined:

```env
# MinIO access
MINIO_ENDPOINT=...
MINIO_ACCESS_KEY=...
MINIO_SECRET_KEY=...

# ClickHouse connection
DATABASE_URL=...
DB_SCHEMA=...

# Output directory (local execution uses relative path)
DOWNLOAD_OUTPUT_DIR=./data

# LLM provider configuration
LLM_PROVIDER=...
LLM_API_KEY=...
LLM_MODEL=...
```

## 5.1 Running the Pipeline Using Python (Virtual Environment)

This method is recommended during development when rapid iteration is needed.

### Step 1: Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # Linux/MacOS
# .venv\Scripts\activate         # Windows
```

### Step 2: Install the project as a Python package

The `pyproject.toml` defines the dependencies and entry points.

```bash
pip install .
```
This makes the command `dataapp-cli` available in the terminal.

### Step 3: Run the full ETL pipeline

```bash
dataapp-cli
```

This executes:

1. MinIO ingestion

2. PDF → TXT conversion

3. LLM-based structured extraction

4. Data Warehouse initialization

5. View creation

6. Fact and dimension loading

The process uses the environment variables defined in .env.
When running locally, DOWNLOAD_OUTPUT_DIR should point to a relative path such as:

```bash
DOWNLOAD_OUTPUT_DIR=./data
```
to ensure that outputs are stored inside the project’s `data/` folder.

## 5.2 Running the Pipeline Using Docker

Running the pipeline via Docker is recommended when consistent environments are required or when system dependencies (e.g., Tesseract OCR, poppler utilities) pose installation challenges.

### Step 1: Build and start the container

```bash
docker compose up --build
```

What the Docker environment does:

* Installs required system libraries for PDF processing and OCR.

* Installs the project package inside the image.

* Mounts the local data/ directory inside the container at /app/data.

* Automatically executes dataapp-cli once the container starts.

### Environment variables for Docker execution

When using Docker (but not Airflow), the .env still uses relative paths:

```bash
DOWNLOAD_OUTPUT_DIR=/app/data
```
Since the container defines `/app` as its working directory, the output is preserved on the host through the volume defined in `docker-compose.yml`.

# 6. Airflow Orchestration and Automated Execution

Apache Airflow serves as the orchestration layer that automates and schedules the execution of the DataAPP pipeline. Although the pipeline can be executed manually or via Docker, Airflow introduces operational reliability by ensuring that all ETL steps run in the correct order, with monitoring, retry mechanisms, and full traceability.

## 6.1 Purpose of Airflow in the Architecture

Airflow was adopted for three main reasons:

1. **Scheduling:** Automatically triggers the pipeline at predefined intervals (e.g., daily at 06:00).
2. **Orchestration:** Ensures strict task dependency ordering across Extract, Transform, and Load stages.
3. **Observability:** Provides a web UI with logs, run history, task status, and retry attempts.

This aligns the DataAPP with production-grade data engineering practices while minimizing manual intervention.

## 6.2 DAG Structure

The DAG `dataapp_full_pipeline.py`, located in `airflow/dags/`, connects all pipeline steps in sequence:

1. `extract_minio` — Runs `run_minio_ingestion()`
2. `transform_pdf_to_text` — Runs `run_pdf_text()`
3. `transform_llm_extraction` — Runs `run_llm_extraction()`
4. `init_clickhouse_dw` — Runs `run_init_db()`
5. `init_clickhouse_views` — Runs `run_init_views()`
6. `load_json_to_clickhouse` — Runs `run_load_from_json()`

The schedule interval is:

```python
schedule_interval="0 6 * * *"
```
indicating a daily automated refresh of the Data Cube.

Airflow does not modify business logic; it only invokes the modular pipeline components already implemented in the codebase.

## 6.3 Required Environment Variables

Airflow uses the same `.env` file required for local execution. Essential variable include:

```bash
MINIO_ENDPOINT=
...
DOWNLOAD_OUTPUT_DIR=/opt/project/data <- it must change here
```

These are mounted automatically by `docker-compose-airflow.yml.`

## 6.4 Running Airflow

To start the Airflow environment:

```bash
docker compose -f docker-compose-airflow.yml up --build
```

The scheduler and webserver will initialize, and the interface becomes available at:

```bash
http://localhost:8080
```

Once running, the DAG can be:

* Triggered manually through the UI

* Allowed to run automatically on its daily schedule

* Inspected for logs, failures, retries, and execution history

## 6.5 Running the DAG Manually

If you prefer to trigger the pipeline directly from Airflow:

* Open the Airflow UI

* Locate the DAG `dataapp_full_pipeline`

* Click Trigger DAG

Airflow will execute all ETL steps in the correct order.

<div align="center">
<sub>Figure 8 - Airflow Interface</sub>

<img src="../../assets/airflow.png" width="100%" >

<sup>Source: Material produced by the authors (2025)</sup>
</div>

# 7. Testing and Validation Strategy

To ensure pipeline reliability in production, we adopted a **Real Integration Testing** strategy. This suite validates effective communication between architecture components (MinIO, Extractors, LLM, and ClickHouse) within the Dockerized environment.

## 7.1 Test Execution via Docker

Since the application depends on system libraries and internal network connectivity, tests are injected directly into the container at runtime.

**Execution Command:**
```powershell
docker compose run --rm -v ${PWD}/tests:/app/tests --entrypoint "sh -c" dataapp-app "pip install pytest && pytest tests/"
```

## 7.2 Success Scenarios (Happy Paths)

The success tests ensure that, under ideal conditions, data flows correctly from end to end. These are implemented in the tests/test_happy_paths.py file.

| Layer | Test | Expected Behavior |
| :--- | :--- | :--- |
| *1. Data Source* | test_minio_connection_real | The system connects to the Data Lake using .env credentials and successfully lists available buckets. |
| *2. Transform (PDF)* | test_pdf_extraction_real_file | A valid synthetic PDF is generated. The extractor processes the file via PyMuPDF (native mode) and generates a clean .txt file. |
| *3. Transform (LLM)* | test_llm_extraction_real_api | Sends a test text to the LLM API. The system receives the response, validates the JSON, and saves it to the local cache. |
| *4. Load (DW)* | test_warehouse_load_real_db | Inserts a valid JSON record into ClickHouse. The test confirms that Dimension and Fact tables accept the data without errors. |

## 7.3 Failure Scenarios (Sad Paths)

&emsp;These tests force real error conditions to validate exception handling and the logging system. These are implemented in the [tests/test_sad_paths.py](/tests/test_sad_paths.py) file.

| Layer | Test | Expected Behavior |
| :--- | :--- | :--- |
| *1. Data Source* | test_minio_missing_file_sad | Attempts to download a non-existent ("ghost") file. The system must return None and log the warning without interrupting the process. |
| *2. Transform (PDF)* | test_pdf_corrupted_file_sad | Attempts to process a file renamed to .pdf containing binary garbage. The system must capture the error and mark the status as failed. |
| *3. Transform (LLM)* | test_llm_invalid_key_sad | Forces the use of an invalid API Key. The system must fail authentication and ensure no spurious data is saved to the Data Lake. |
| *4. Load (DW)* | test_warehouse_db_connection_fail_sad | Simulates an incorrect database URL (non-existent host/port). The system must raise a handled connection exception. |

## 7.4 Acceptance Criteria

&emsp;For Pull Request (PR) approval and Deployment, the execution of the full test suite must meet the following criteria:

1.  *Total Tests:* 8 scenarios executed (4 Happy + 4 Sad).
2.  *Result:* 100% approval rate (8 passed).
3.  *Environment:* Tests must pass inside the project's official Docker container, ensuring parity with the production environment.