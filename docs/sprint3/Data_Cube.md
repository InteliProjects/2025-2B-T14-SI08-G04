# SKZ Oberle — Automated Document ETL Pipeline & Data Warehouse

## 1. Introduction

&emsp;This document describes the complete ETL pipeline developed for **SKZ Oberle**, responsible for ingesting, transforming, and structuring heterogeneous accounting documents into a consolidated **ClickHouse Data Warehouse**.

&emsp;The pipeline processes documents from multiple sources (PDF, TXT, XML), applies OCR when necessary, uses an LLM for semantic extraction, and stores the final structured content in a flexible **Entity–Attribute–Value (EAV)** model. This architecture is suitable for large-scale analytics and future integration with the company’s **DataApp**.

&emsp;The objective of this documentation is to provide:

*   A clear description of each pipeline stage.
*   The directory structure of the project.
*   Execution instructions.
*   The architecture of the Data Warehouse.
*   An explanation of the LLM-based extraction.
*   Instructions on how the final data is loaded and queried.

&emsp;This document reflects the **final implementation**, which evolved from an initial star schema concept to a more flexible EAV model to better handle document heterogeneity.

&emsp;**Technical Execution Guide:** For a guide on executing each pipeline stage, refer to the `src/pipeline/_execution-guide.md` file. It serves as an operations manual for the ETL process.

### 1.1 Data Modeling Rationale: A Hybrid Approach

&emsp;A traditional star schema, while powerful for structured data, is ill-suited for this project's core challenge: extreme document heterogeneity. Forcing diverse documents like `CADESP`, `CTE`, and `CTM` into a single fact table with a fixed column for every possible attribute would result in a massively sparse and unmanageable structure. Each new document type or field would necessitate a disruptive `ALTER TABLE` operation, making the warehouse rigid and difficult to scale. This approach creates a maintenance bottleneck and fails to adapt to the evolving nature of the source data.

&emsp;To address this, we adopted a hybrid model that combines the strengths of a star schema with the flexibility of an Entity-Attribute-Value (EAV) pattern. Core analytical axes—such as clients, document types, and time—are modeled as standard dimension tables, enabling fast, indexed joins and filtering. The variable attributes of each document are then stored within a `Map(String, String)` in the fact table. This EAV approach provides maximum adaptability, allowing the system to ingest any new field or document structure without requiring schema modifications. The result is a scalable, future-proof architecture that balances analytical performance with operational flexibility.

## 2. Project Structure

```
22025-2B-T14-SI08-G04/
└── src/
    │
    ├── 1-minio_extraction.ipynb          # Extracts files from MinIO
    ├── 2-pdf_to_text.ipynb               # Converts PDFs → TXT
    ├── 3-llm_extractor.ipynb             # Extracts structured fields using LLM
    │
    ├── pipeline/
    │   └── 4-clickhouse_population.ipynb # Loads data into ClickHouse DW
    │
    ├── data/                             # Stores raw and processed files
    ├── json_extractor_output/
    │   └── data.json                     # Final structured JSON from LLM
    │
    └── .env    
```

**Required Pre-Existing Folders:**

*   `/src/data`
*   `/src/json_extractor_output`

> **Note:** These folders must be created manually before running the pipeline, as they serve as output directories for the initial stages.

## 3. Environment Variables

The `.env` file provides all external service configurations:

### MinIO

```
MINIO_ENDPOINT=10.8.8.10:9000
MINIO_ACCESS_KEY=20254si08
MINIO_SECRET_KEY=20254si08
```

### ClickHouse

```
DATABASE_URL="clickhouse+native://default:<password>@10.8.8.10:8123/DATABASE_G04"
DB_SCHEMA=DATABASE_G04
```

### Pipeline

```
DOWNLOAD_OUTPUT_DIR=../data
```

## 4. ETL Pipeline Overview

&emsp;The pipeline consists of **four sequential Jupyter Notebooks**, each responsible for a specific transformation stage:

1.  **MinIO Extraction:** Downloads source documents from object storage.
2.  **PDF → Text Conversion:** Converts PDF files to plain text, using OCR if needed.
3.  **LLM-Based Field Extraction:** Sends document text to an LLM to extract structured data as JSON.
4.  **ClickHouse Data Warehouse Load:** Populates the dimensional model in ClickHouse with the extracted data.

&emsp;Each stage produces structured outputs that are consumed by the next, ensuring a modular and traceable workflow.

## 5. Stage 1 — MinIO Extraction

*   **Notebook:** `/src/1-minio_extraction.ipynb`
*   **Output:** Raw files stored in `/src/data/<DOCUMENT_TYPE>/`

The pipeline connects to the internal MinIO server and downloads all configured document types, organizing them into subdirectories.

## 6. Stage 2 — PDF-to-TXT Conversion

*   **Notebook:** `/src/2-pdf_to_text.ipynb`
*   **Output:** `.txt` files saved in the same directory as the original PDF.

This stage uses `PyMuPDF` for digitally native text and `Pytesseract` for OCR on image-based PDFs, ensuring all documents are converted to a clean text format for the next stage.

## 7. Stage 3 — LLM Extraction (gemma3-latest)

*   **Notebook:** `/src/3-llm_extractor.ipynb`
*   **Output:** A single structured `data.json` file in `/src/json_extractor_output/`.

&emsp;This is the core extraction step. For each document, a request containing a system prompt, an extraction plan (schema), and the full document text is sent to the `gemma3-latest` model. The LLM returns a JSON object with the extracted fields, which are aggregated into the final `data.json` file.

## 8. Stage 4 — ClickHouse Data Warehouse Load

*   **Notebook:** `/src/pipeline/4-clickhouse_population.ipynb`
*   **Input:** `/src/json_extractor_output/data.json`
*   **Output:** Rows inserted into the Data Warehouse tables.

&emsp;This final stage parses the `data.json` file, dynamically creates dimension records (e.g., for new clients or document types), and loads the data into the fact table.

## 9. Data Warehouse Architecture

&emsp;The DW uses a **document-centric dimensional model** with an **EAV (Entity–Attribute–Value)** structure to accommodate the high variability of fields across different document types.

### 9.1 Dimension Tables

#### `dim_client`
Stores unique entities (companies or individuals) identified in the documents.
*   **Purpose:** Allows grouping and filtering facts by client, using identifiers like CNPJ, CPF, or legal name.

#### `dim_document_type`
A metadata table that catalogs the types of documents processed.
*   **Purpose:** Enables analysis based on document category (e.g., CADESP, CTM, SPED).

#### `dim_time`
A standard date dimension generated from timestamps within the documents.
*   **Purpose:** Supports time-based analysis (e.g., daily, monthly, quarterly trends).

#### `dim_file`
Stores metadata for each source file processed by the pipeline.
*   **Purpose:** Ensures traceability from the final data back to the original source file.

### 9.2 Fact Table — `fact_document`

**Grain:** One row represents one complete processed document.

| Column | Type | Description |
|---|---|---|
| `client_id` | UInt64 | Foreign key to `dim_client`. |
| `document_type_id` | UInt64 | Foreign key to `dim_document_type`. |
| `time_id` | UInt64 | Foreign key to `dim_time`. |
| `file_id` | UInt64 | Foreign key to `dim_file`. |
| `data_value` | Map(String, String) | EAV model storing all extracted fields as key-value pairs. |
| `raw_identifier` | String | The primary identifier found in the document (e.g., CNPJ). |
| `status` | String | Processing status (e.g., 'processed'). |
| `processed_at` | DateTime | Timestamp of when the record was loaded. |

**Why an EAV Model?**
&emsp;A traditional star schema would require a rigid column structure, which is impractical for heterogeneous documents where fields vary significantly (e.g., a "CADESP" has different fields than a "CTM"). The `Map(String, String)` type in ClickHouse allows us to store any number of fields without altering the table schema, providing maximum flexibility.

## 10. How to Run the Pipeline

**Prerequisites:**
*   A configured Python environment with all dependencies installed.
*   Tesseract OCR installed and available in the system's PATH.
*   Access to the running MinIO and ClickHouse instances.
*   A correctly filled `.env` file in the `/src/` directory.

**Execution Steps:**
1.  Ensure the output folders `/src/data/` and `/src/json_extractor_output/` exist.
2.  Run the notebooks sequentially in the following order:
    1.  `1-minio_extraction.ipynb`
    2.  `2-pdf_to_text.ipynb`
    3.  `3-llm_extractor.ipynb`
    4.  `pipeline/4-clickhouse_population.ipynb`

&emsp;Upon completion, the ClickHouse Data Warehouse will be populated with the data from the source documents.

## 11. Query Examples

### Get all CADESP documents
```sql
SELECT *
FROM fact_document
WHERE document_type_id = (
  SELECT id FROM dim_document_type WHERE name = 'CADESP'
);
```

### Access a specific field from the EAV map
```sql
-- Get the 'razao_social' from documents that have it
SELECT data_value['razao_social']
FROM fact_document
WHERE mapContains(data_value, 'razao_social');
```

### Count documents per client
```sql
SELECT
    c.razao_social,
    count(*) AS document_count
FROM fact_document AS f
JOIN dim_client AS c ON f.client_id = c.id
GROUP BY c.razao_social
ORDER BY document_count DESC;
```

## 12. Production Readiness Considerations

&emsp;To deploy this pipeline in a production environment, the following enhancements are recommended:

*   **Orchestration:** Migrate notebooks to Python scripts and manage them with an orchestrator like Airflow, Prefect, or Dagster.
*   **Idempotency:** Implement checks to prevent reprocessing of already ingested files.
*   **Error Handling:** Add robust retry logic, especially for network-dependent tasks like LLM API calls.
*   **Monitoring:** Set up logging and alerting to monitor pipeline health and data quality.
*   **Schema Versioning:** Implement a system to manage and version the LLM extraction plans.

## 13. Conclusion

&emsp;This pipeline successfully converts heterogeneous accounting documents into structured, queryable records. By leveraging OCR, LLM-based semantic extraction, and a flexible EAV-based Data Warehouse in ClickHouse, the architecture is scalable, adaptable, and ready to support the analytical needs of the SKZ Oberle DataApp.