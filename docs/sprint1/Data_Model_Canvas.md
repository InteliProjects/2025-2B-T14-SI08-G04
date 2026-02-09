# 1. Data Discovery with Data Model Canvas

[Canvas Link](https://www.figma.com/design/3AIU1T0dvLtVIE0hpvMuE8/Data-Product-Canvas--DPC---Community-?node-id=0-1&p=f)

## 1.1 Value Proposition

&emsp;Clearly define the value the product or service will deliver to users.
The solution delivers a **unified and automated corporate data platform** that centralizes SKZ Oberle’s accounting, tax, and financial information. It provides **fast and secure data access, consistent and cleaned data** for internal analysis as well as a scalable foundation for future AI-based financial assistant integration. This value enables the company to replace fragmented workflows with a **reliable and structured data environment** that supports decision making and efficiency.

&emsp;Highlight how this value is aligned with the partner’s specific needs.
The solution directly responds to SKZ Oberle’s current challenges:
* **Fragmented data sources:** Information is dispersed across systems, making retrieval and analysis slow.
* **Lack of traceability:** Manual data handling reduces transparency and increases the risk of errors.
* **Need for modernization:** The company aims to prepare its data infrastructure for future AI applications.

&emsp;By providing centralized, secure, and standardized data access, the project aligns precisely with SKZ Oberle’s strategic goal of improving internal **efficiency, governance, and readiness for intelligent automation.**

&emsp;Demonstrate that the value proposition is supported by insights generated during the data analysis.
The data analysis conducted in section **1.4** validates this value proposition on three fundamental levels.

1.  **Addressing Core Pain Points:** It confirms the platform's ability to ingest "dirty" data, addressing SKZ Oberle’s core pain points of fragmentation and inconsistency. The class `DataPipeline` successfully processed image-based PDFs, such as `Certidao_Casamento.pdf`—a challenge the partner identified as "PDF-only bank data"—proving we can deliver consistent and clean data even from unstructured sources. Furthermore, the `_find_header_row` function accurately detected and skipped inconsistent headers in files like `Relatório Gerencial`, demonstrating our capacity to handle the "lack of consistent template" the partner reported.
2.  **Validating AI Scalability:** The analysis validates the solution as a **scalable foundation for future AI integration**. Instead of manually defining a data model, an **AI Planner agent** read the `manifesto_dados.md` data catalog and automatically generated the `plano_de_extracao.json`. This JSON file itself serves as the "**data naming and documentation baseline**" and "**standardized structure**" that the partner defined as an MVP requirement.
3.  **Proving Business Insight Capability:** The exploratory analysis proved this foundation can generate the precise business insights the partner desires. By running Spark queries on the `Relatório Contas a pagar` data, we validated the extraction of key columns like `agente_pagador` and `valor_pago`, which is the first concrete step toward answering the business question, **"Which clients are the most profitable?"**. Similarly, analyzing CADESP files proved we can extract the `cnae_principal`, enabling the client segmentation required for their DaaS model.

&emsp;In summary, the data analysis did not just identify what could be done; it **prototyped and executed the core of the value proposition**: transforming fragmented data into a standardized, AI-governed data asset ready to generate business insights.

## 1.2 Data Structure

&emsp;Our data structure is designed to overcome SKZ Oberle's challenge of fragmented data scattered across PDFs, spreadsheets, and XMLs. We utilize a data pipeline centered around a Data Lake architecture to systematically collect, process, and make this information accessible, as exemplified in the diagram below.

<div align="center">
<sub><b>Figure 1 — Data Journey Diagram</b></sub><br>
<img src="../../assets/data-journey-diagram.png" width="100%" alt="High-level data journey: MinIO sources -> ETL -> Data Lake -> Data Analysis">
<br><sup>Source: Material produced by the authors (2025)</sup>
</div>

&emsp;This diagram illustrates the high-level flow from raw data sources in MinIO, through the ETL processing steps, resulting in curated data within the Data Lake, ready for analysis.

1. **Collection & Raw Storage:**
   - **Sources:** We gather diverse client documents like CADESP, CTM, financial reports (Contas a Pagar/Receber), fiscal files (XML NF-e, CT-e), and compliance proofs (Recibo SPED, IBGE).
   - **Process:** These files (PDFs, XLSX/XLT spreadsheets, and XMLs) are ingested into MinIO Object Storage. This preserves originals for auditability and reprocessing.

2. **Processing & Structuring:**
   - **Technology:** An ETL pipeline using Python and Apache Spark processes the raw files from MinIO.
   - **Transformation:** Reading files (PDFs, XLSX, XML), extracting text from PDFs (PyMuPDF and OCR fallback), parsing specific fields, standardizing spreadsheets, parsing XML structures, cleaning and validating (e.g., CNPJs, dates), and normalizing formats.
   - **Storage:** The cleansed and structured outputs are stored back in MinIO, using an optimized columnar format such as Parquet.

3. **Curated Storage & Usage:**
   - **Technology:** Further Spark jobs perform joins, aggregations, and KPI calculations to create analysis-ready datasets.
   - **Logical Schema:** The curated tables and their key fields are defined in the Data Structure Diagram (Figure 2).
   - **Consumption:** Spark SQL can query these Parquet tables directly in MinIO. Analysts can use notebooks for exploration, BI tools can later connect for dashboards, and the future AI Assistant can query the curated layer.

<div align="center">
<sub><b>Figure 2 — Data Structure Diagram</b></sub><br>
<img src="../../assets/data-structure-diagram.png" width="100%" alt="Logical schema of curated tables in the data lake">
<br><sup>Source: Material produced by the authors (2025)</sup>
</div>

&emsp;This structured approach transforms inaccessible raw data into a queryable, traceable, and reliable asset, enabling efficient analysis and paving the way for future AI capabilities.

## 1.3 User Profile

&emsp;The end users who will benefit from the centralized data solution at SKZ Oberle can be divided into two main groups: **primary (operational) users** and **secondary (strategic) users**. The primary users are the technical front line, composed of accountants, tax specialists, and financial analysts. Secondary users include engagement managers, operations managers, and directors/partners.

&emsp;The core need of these users, in the context of the problem, is to overcome **data fragmentation and manual consolidation**. Currently, these professionals interact with data through a disconnected mosaic of tools, including spreadsheets, multiple ERP systems (like Domínio and Omie), bank exports, and email attachments. The frustrations arising from this process are severe: time-consuming manual reconciliations, spreadsheet version control issues, slow data refreshes, and inconsistent KPI definitions across sources.

&emsp;A typical workflow, such as "assessing a client's financial health," illustrates the problem: the user must manually collect data from spreadsheets, ERPs, banks, and tax portals; then, normalize and reconcile this data (mapping accounts, aligning periods, removing duplicates); only then can they calculate the indicators. This process consumes dozens of hours weekly that could be allocated to higher-value analysis.

&emsp;Users need a platform that transforms this process by providing **automated ingestion, standardized mappings, and governed KPIs, with near-real-time updates.**

&emsp;The insights required for decision-making are proactive and strategic in nature. Users need to shift from merely "collecting and cleaning data" to being able to "**analyze it**". The decisions that need to be made faster include:
* Client profitability and pricing adjustments.
* Cash-flow and working-capital guidance (AP/AR).
* Detection of tax exposure and compliance risks.
* Identification of clients at risk of churn.

The platform must be capable of answering complex analytical questions that are currently unfeasible, such as: "Which clients have the highest profit margins this quarter?", "What are the top three causes of declining cash flow in the logistics segment?", or "List clients whose DSO (Days Sales Outstanding) has increased by more than 20% month-over-month".

## 1.4 Data Analysis and Extraction Methodology

*You may access the data and notebook through the `src`*

&emsp;As per artifact 1.4, the objective of this section is to explore the data and generate *insights* that will inform the Data Model Canvas.

### Rationale for the Approach: A Hybrid Pipeline

&emsp;The data received by the accounting firm is heterogeneous (**text PDFs, image PDFs, XLSX, and XLTs**) and unstructured. A traditional ETL approach would fail. To address this, a two-phase pipeline was built:

**Phase 1: Ingestion and Cataloging (The `DataPipeline` Class)**

1.  **Reading and Conversion:** The `DataPipeline` class was created to scan the data directory, identify file types, and perform the initial preprocessing required by the artifact:
    * **PDFs:** A "**Plan A / Plan B**" logic was implemented. The pipeline first attempts pure text extraction (`PyMuPDF`). If the text is too short or contains watermarks (e.g., "CamScanner"), it automatically triggers a "Plan B" using OCR (`Tesseract` and `Poppler`), ensuring that even scanned documents (like `Certidao_Casamento.pdf`) are read.
    * **Spreadsheets (XLSX/XLT):** First, a `_find_header_row` function detects the actual start of the table, skipping dirty headers (as seen in `Relatório Gerencial`). Then, the files (`.xlsx` and `.xlt`) are read with `pandas` and **immediately converted to Spark DataFrames** (`spark.createDataFrame()`).
2.  **Cataloging (The Manifest):** The output of Phase 1 is not the data itself, but a machine-readable catalog, **`manifesto_dados.md`**. This file lists each document, its type, and a sample of its content (text or table schema).

**Phase 2: Planning (The "Planning Agent")**

&emsp;Instead of hard-coding what to extract, we used an **AI Agent (LLM via LangChain) as an Accounting Domain Expert**.

1.  **Master Prompt:** The agent was instructed with the firm's business objectives (Client Profile, Financial Health, Tax Risk, Cross-Sell).
2.  **Manifest Analysis:** The agent read the `manifesto_dados.md` (the catalog).
3.  **Extraction Plan:** The result is the **`plano_de_extracao.json`**. This JSON is, in practice, the **first version of the requested "Data Model Canvas"**. It defines, for each document type, which entities are crucial and why.

&emsp;The generated JSON is the final proof that this architecture works: it provides an explicit map of what must be extracted and analyzed per document type.

### 2. Exploratory Analysis with Spark (Plan Validation)

&emsp;Now, with the "Extraction Plan" (the JSON) and the "Raw Data" (the Spark DataFrames in memory), we can perform the exploratory analysis.

&emsp;In the implementation notebook, we load `plano_de_extracao.json` and use it to validate the extracted datasets through Spark queries executed over the DataFrames produced by the pipeline.

### 3. Conclusion/Result

&emsp;The **hybrid pipeline architecture** successfully addressed the primary challenge of processing heterogeneous and unstructured data, which would have rendered a traditional ETL approach ineffective. The process detailed in this notebook, from constructing the manifesto to identifying target data, provides a clear path to extracting valuable insights from the analysis.

### Quantitative Evidence (Pipeline Outputs)

&emsp;To strengthen the artifact with data-driven evidence, we summarize measurable outputs produced by the pipeline execution and the Spark validation steps.

| Metric | What it measures | How to obtain (source of truth) |
|---|---|---|
| Total files ingested | Coverage of the ingestion process | Count files scanned by `DataPipeline` run logs / manifest |
| OCR fallback rate (Plan B %) | How often unstructured PDFs required OCR | `(# PDFs processed with OCR) / (# PDFs)` |
| Avg. processing time per file | Performance baseline for the ETL | Notebook timing (`time` / Spark job duration logs) |
| Rows extracted (AP / AR reports) | Usable volume for analytics | `df.count()` for `rpt_contas_a_pagar` / `rpt_contas_a_receber` |
| Key-field extraction success | Reliability of critical columns | Null-rate checks (e.g., `% null` in `valor_pago`, `cnpj`, `data_emissao`) |

&emsp;These metrics can be exported directly from the notebook execution to make the project’s results auditable and reproducible.

## 1.5 Use Cases

## Use Cases - Data Foundation Project for SKZ Oberle

&emsp;The purpose of this section is to illustrate how SKZ Oberle’s Data Foundation Project can be applied in real-world scenarios to improve decision-making and operational efficiency. By presenting practical use cases, we aim to demonstrate how the data pipeline and structured architecture built throughout this project can transform raw accounting, tax, and financial data into valuable business insights.

&emsp;These examples are aligned with the partner’s context and the organization’s strategic goals of unifying, securing, and optimizing its data management processes.

### Use Case 1 – Automated Financial Consolidation

**Scenario:**
&emsp;Before the project, SKZ Oberle’s financial team spent several days each month manually consolidating spreadsheets, SQL exports, and ERP reports to prepare financial statements.

**Data-driven Solution:**
&emsp;With the new data pipeline, information from all data sources is automatically cleaned and stored in the curated layer of the Data Lake (optimized Parquet datasets in MinIO). Using predefined queries and APIs, the finance team can now generate consolidated reports in minutes.

**Business Impact:**
* Reduces manual work and human error.
* Speeds up monthly and quarterly closings.
* Enables faster strategic decision-making.

**Example Decision:**
&emsp;The CFO can immediately detect irregularities in cash flow or expense categories and act on them in real time.

### Use Case 2 – Predictive Tax Compliance Monitoring

**Scenario:**
&emsp;Tax compliance used to depend on scattered data and manual document checks, increasing the risk of late submissions or incorrect filings.

**Data-driven Solution:**
&emsp;The unified data platform provides a **single source of truth for all tax data**. Automated validation scripts flag missing or inconsistent tax entries. This creates a foundation for future integration with predictive analytics to forecast tax risks.

**Business Impact:**
* Reduces compliance errors and penalties.
* Improves auditing traceability.
* Builds confidence for AI-powered compliance automation in future phases.

**Example Decision:**
&emsp;Tax managers can prioritize reviewing flagged inconsistencies before submission deadlines, preventing costly fines.

### Use Case 3 – Executive Decision Dashboard

**Scenario:**
&emsp;Executives lacked a holistic view of company performance due to fragmented data from accounting and operational systems.

**Data-driven Solution:**
&emsp;The pipeline feeds clean, structured data into visualization tools, allowing creation of customized executive dashboards. Even though dashboards are not in scope for this MVP, the system already provides accessible query endpoints and APIs for that integration.

**Business Impact:**
* Empowers data-driven culture at the executive level.
* Improves strategic alignment between departments.
* Provides real-time indicators for revenue, costs, and profitability.

**Example Decision:**
&emsp;Executives can analyze profitability by business unit and reallocate resources efficiently based on evidence.

&emsp;These use cases highlight the tangible value of the Data Foundation Project for SKZ Oberle. By enabling automation, reliability, and accessibility of accounting and financial data, the system empowers professionals at all levels — from analysts to executives — to make faster, evidence-based decisions.

&emsp;This approach aligns with the principles of *data storytelling* and *scenario thinking* (DAMARLA; LAKSHMI, 2021), demonstrating that the success of a data solution depends not only on technical accuracy but also on its ability to guide meaningful human actions.

### Reference

DAMARLA, Praveen; LAKSHMI, P. **Storytelling with Data: How Narrative Drives Data-Driven Decisions.** *International Journal of Data Science*, v. 4, n. 2, p. 45–58, 2021.
