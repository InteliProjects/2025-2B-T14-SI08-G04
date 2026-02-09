# Data Ingestion Structure

&emsp;This document details the **ETL (Extract, Transform, Load)** process developed for the "La Source" project, in accordance with the Sprint 2 requirements. The objective is to create a robust structure for data ingestion from the Object Storage (MinIO), handling the diverse file formats (PDFs, XLSX, XLT, XMLs), and preparing them for advanced analysis in our Data Warehouse (OLAP).

&emsp;The pipeline described herein is documented and scripted, ensuring reproducibility and meeting the evaluation criteria.

## 1. Architectural Approach

&emsp;The project's central challenge is the extreme heterogeneity of the source data:
* **PDFs:** Some are pure text PDFs (e.g., `CADESP`), while others are scanned images (e.g., `Certidao_Casamento.pdf`).
* **Spreadsheets:** Multiple layouts (`.xlsx`, `.xlt`) exist for the same business concept (e.g., 7 different reports for "Accounts Payable").
* **XMLs:** Hierarchical data that requires parsing (e.g., `NF-e`, `CT-e`).

&emsp;A traditional ETL pipeline (Extract all, Transform all, Load all) would be inefficient. Therefore, we have adopted a multi-stage approach we call **"EetlTL"**:

1.  **E (Extract - Bronze):** Extraction of the raw files (PDF, XLSX, XML) from the Object Storage (MinIO).
2.  **e(t) (extract-text/transform - Silver):** A first, lightweight transformation. The goal is to convert all formats into a single, clean, intermediate format: **JSON**.
    * PDFs are read (via PyMuPDF or OCR) and their content is extracted.
    * Spreadsheets are read, harmonized (as seen in `xlxs.ipynb`), and converted to JSON.
    * XMLs are parsed and converted to JSON.
3.  **L (Load - Silver/Gold Interface):** The clean, structured JSON is loaded directly into **ClickHouse**, our Data Warehouse (OLAP). This is the crucial step for this sprint.
4.  **(T) (Transform - Gold):** *In future Sprints*, we will perform the heavy transformations (aggregations, joins, KPIs) *within* ClickHouse, using SQL to query the JSON data.
5.  **(L) (Load - Gold):** *In future Sprints*, the results of these transformations will be saved as new tables or materialized views in ClickHouse for final consumption.

&emsp;In this Sprint 2, we are focused on the **`E-e(t)-L`** stages, ensuring the data is clean, standardized, and loaded into the Data Warehouse.

## 2. Pipeline Implementation

&emsp;The following details how the pipeline fulfills the checklist requirements.

### 2.1. Extraction Process

&emsp;The extraction process is defined and functional, connecting directly to the Object Storage (MinIO).

* **Source:** MinIO.
* **Script:** The `xlxs.ipynb` notebook demonstrates the connection, authentication, and listing of objects from a specific prefix (folder).
* **Functionality:** The `DataPipeline` class (in `data_analysis.ipynb`) and the scripts in `xlxs.ipynb` successfully read the `.pdf`, `.xlsx`, and `.xlt` files from the bucket for processing.

### 2.2. Transformation Steps

&emsp;The transformation steps (cleaning, standardization, enrichment) are implemented clearly and reproducibly. This is the **e(t)** step of our approach.

#### A. Spreadsheet Transformation (XLSX/XLT)

&emsp;Demonstrated in `xlxs.ipynb`:
1.  **Schema Detection:** Identification of multiple schemas (families) for the same concept (e.g., 7 "Accounts Payable" files).
2.  **Schema Harmonization:** Definition of a **Canonical Schema** (`STANDARD_COLUMNS`) and creation of mapping dictionaries (`FAMILY_A_MAP`, `FAMILY_B_MAP`, etc.) to translate source columns.
3.  **Cleaning and Standardization:** Rigorous data type cleaning (Excel serial dates, text-based monetary values) and handling of nulls (`NaN`, `NaT`) to `None`.
4.  **Enrichment:** Addition of an `origem_arquivo` (source file) column for traceability.
5.  **Final Output:** The clean DataFrame is converted into a list of **JSON** objects.

#### B. PDF Transformation (Text/Image)

&emsp;Demonstrated in the `data_analysis.ipynb` draft:
1.  **Hybrid Approach (Plan A/B):** The pipeline uses `PyMuPDF` for text extraction (Plan A) and automatically triggers `Tesseract` (OCR) if the PDF is an image (Plan B).
2.  **Final Output:** The extracted text is prepared for parsing and conversion into **JSON**.

#### C. XML Transformation

1.  **Extraction and Structuring:** The pipeline will use `lxml` to parse the hierarchical structure of the XML.
2.  **Mapping:** XPath expressions will extract key fields (e.g., `chave_acesso`, `cnpj_emitente`, `vNF`).
3.  **Final Output:** The extracted data will be structured as **JSON**.

### 2.3. Load Stage

&emsp;This is the **L** step of our architecture and perfectly fulfills requirement 3.3.

* **Data Warehouse (OLAP):** **ClickHouse**.
* **Load Structure:** Data is not loaded into rigid relational tables. Instead, we use a flexible, high-performance ingestion table (e.g., `la_source.data_events`) with the following schema:

| Column | Type | Description |
| :--- | :--- | :--- |
| `timestamp` | `DateTime` | The moment the data was processed and ingested. |
| `data_value` | `JSON` | The complete JSON object containing the clean data (a PDF record, a spreadsheet row, etc.). |
| `data_tag` | `String` | An identification tag (e.g., `xls_contas_a_pagar_la_source`, `pdf_cadesp`, `xml_nfe`). |

* **Alignment and Performance:**
    1.  **Flexibility:** Storing data as `JSON` in ClickHouse allows us to ingest 13 different document types without creating 13 separate tables.
    2.  **Performance:** ClickHouse is optimized to ingest and query `JSON` data at high speed.
    3.  **Traceability:** The `data_tag` allows us to track and query data by its exact origin.
    4.  **Robustness:** This structure is "properly configured" as it decouples ingestion (this sprint) from business transformation (future sprints), which will use SQL to query fields within the `JSON` (e.g., `SELECT data_value:cnpj FROM ... WHERE data_tag = 'pdf_cadesp'`).

### 2.4. Documentation and Reproducibility

* **Scripted Pipeline:** The entire process is contained in executable Python scripts (Jupyter Notebooks `data_analysis.ipynb` and `xlxs.ipynb`), which now include the JSON conversion logic and the load function for ClickHouse (e.g., `client.insert(...)`).
* **Documentation:** This file (`Data_Ingestion.md`) serves as the central documentation for the process.
* **Dependencies:** The `requirements.txt` file has been updated to include `clickhouse-driver` (or `clickhouse-connect`).

## 3. Architecture Modeling (UML)

&emsp;A UML (Unified Modeling Language) diagram is a standardized method for visually representing the structure and relationships between components in a system. It helps communicate complex architectures in a clear, consistent, and technology-agnostic way.
&emsp;In this project, the UML diagram outlines the architecture of the ETL (Extract, Transform, Load) process — from data ingestion in Object Storage to its transformation, validation, and visualization in the DataAPP. This view summarizes how raw information becomes structured, reliable, and ready for decision-making.

&emsp;The figure below represents the system architecture connecting all ETL and analytical layers.

<div align="center">
<sub>Figure X - System Architecture — ETL to DataAPP</sub>
<img src="../../assets/uml_diagram.svg" width="100%" >
<sup>Source: Elaborated by the authors (2025)</sup>
</div>
<br>

&emsp;The architecture is structured in sequential layers that ensure consistency and traceability throughout the data pipeline:
- **Sources:** Data originates from systems such as ERP (Domain), Omie, and SharePoint, which export structured and semi-structured information into the Object Storage.  
- **Object Storage (MinIO):** Serves as the central repository where data is organized in three layers: **Bronze**, **Silver**, and **Gold**, representing raw, refined, and curated versions of the datasets.  
- **Processing (ETL):** The ETL pipeline extracts data from the Bronze layer, transforms it into standardized formats, and applies validation and quality checks before loading it into the next layers.  
  - **Ingestion** manages the extraction and cataloging of files.  
  - **Transformation** performs cleaning, enrichment, and structural alignment.  
  - **Quality Control** ensures accuracy and completeness before loading to the warehouse.  
- **Data Warehouse (OLAP DW):** Stores processed and validated data using dimensional and fact models optimized for analytical queries.  
- **Access Layer:** Exposes structured and read-only data views through an internal API that connects to the analytical applications.  
- **DataAPP:** Provides dashboards and reports that allow users to explore and visualize insights interactively.  
- **User:** Represents analysts and decision-makers who interpret and act on the data insights.
&emsp;This structure reflects the logical flow shown in the UML diagram, ensuring that each component contributes to a reliable, scalable, and transparent ETL process.

&emsp;The UML diagram consolidates the ETL workflow, showing how data moves from collection to analytical visualization. It highlights transparency and modularity across all layers, ensuring accuracy and reliability in the DataAPP environment. This structure aligns with Big Data integration standards and supports future analytical scalability.
