# **Introduction**

This document describes the purpose of each notebook involved in the ETL pipeline and defines the correct execution order required to process the accounting documents of Skz Oberle’s clients. The goal is to ensure a consistent, reproducible, and organized workflow from raw file extraction to standardized JSON output.

# Extract

## **1. MiniIO Extraction**

The ETL workflow begins with the extraction of raw documents from **MinIO**, the object storage service used by Inteli’s internal infrastructure.

All documents are stored in the *data* bucket and downloaded locally into the project directory under a folder also named **`data/`**. Inside this directory, each document type is stored in a dedicated subfolder to maintain organization and facilitate downstream transformations.

### **Document Types Extracted**

The extraction notebook is configured to retrieve the following document categories:

```python
DOCUMENT_SOURCES: List[DocumentSource] = [
    DocumentSource("CADESP", "CADESP"),
    DocumentSource("Cert. Débitos não inscritos ICMS", "Cert. Débitos não inscritos ICMS"),
    DocumentSource("CERTIDAO_CASAMENTO", "Certidão de casamento"),
    DocumentSource("CRC", "CRC"),
    DocumentSource("CTM", "CTM"),
    DocumentSource("Relatório Contas a pagar", "Relatório Contas a pagar"),
    DocumentSource("Relatório Contas a receber", "Relatório Contas a receber"),
    DocumentSource("Relatório Gerencial", "Relatório Gerencial"),
    DocumentSource("IBGE", "IBGE"),
    DocumentSource("Recibo SPED Fiscal", "Recibo SPED Fiscal"),
    DocumentSource("XML compras e vendas  CTE  SERVIÇOS", "XML compras e vendas  CTE  SERVIÇOS"),
]
```

### **Access Requirements**

To perform the extraction, the following information is necessary:

* **Server IP** (internal Inteli infrastructure)
* **Port**
* **Authentication credentials** for MinIO

Once authenticated, the extraction process recursively downloads the files belonging to the configured document sources.

### **Directory Structure After Extraction**

```
project-root/
│
├── data/
│   ├── CADESP/
│   ├── Certidao_debitos_ICMS/
│   ├── Certidao_casamento/
│   ├── CRC/
│   ├── CTM/
│   ├── Relatorio_contas_pagar/
│   ├── Relatorio_contas_receber/
│   ├── Relatorio_gerencial/
│   ├── IBGE/
│   ├── SPED_Fiscal/
│   └── XML_compras_vendas/
```

Each subfolder contains all raw files extracted for its corresponding document type.


# Transform

## **2. PDF-to-Text Transformation**

After completing the extraction phase, the next stage of the ETL workflow is data transformation. The notebook `pdf_text.ipynb` is responsible for converting all PDF documents into raw text files, enabling subsequent parsing and structured extraction.

### **Tools and Libraries Used**

The transformation step uses the following libraries:

```python
import fitz  # PyMuPDF
from pdf2image import convert_from_path
import pytesseract
```

* **PyMuPDF (`fitz`)** – Used to read and extract text from digital PDFs.
* **pdf2image** – Converts pages of scanned PDFs into images.
* **Tesseract OCR (`pytesseract`)** – Performs optical character recognition when textual content is embedded as an image.

This hybrid approach ensures that both **native-text PDFs** and **image-based PDFs** are handled consistently.

---

### **Workflow Description**

1. The notebook scans the **`data/`** directory — previously populated with files extracted from MinIO.
2. It recursively locates all files with the `.pdf` extension across all subdirectories.
3. For each PDF file:

   * If the file contains extractable text, PyMuPDF retrieves it.
   * If the file is scanned or image-based, the pages are converted into images and processed via Tesseract OCR.
4. The extracted text is saved into a new `.txt` file stored in the **same directory** as the original PDF.
   This preserves organization and ensures traceability during subsequent parsing stages.

---

### **Output Structure**

Each PDF will result in a corresponding `.txt` file:

```
data/
└── CADESP/
    ├── documento_1.pdf
    ├── documento_1.txt   ← generated
    ├── documento_2.pdf
    └── documento_2.txt   ← generated
```

This completes the first transformation phase of the ETL pipeline.

## **3. LLM-Based Data Extraction**

With all PDF files converted into `.txt` documents, the next phase of the ETL pipeline involves extracting structured information using a Large Language Model (LLM). The goal of this step is to transform unstructured text into standardized JSON objects that will later be stored in the `data_value` column of the fact table in the Data Warehouse.

### **3.1 Why Use an LLM Instead of Regex?**

Although traditional methods like **regular expressions** are faster and cheaper, they are not reliable for this use case. The PDF-to-text conversion process often introduces noise and structural inconsistencies, especially with documents that contain:

* Images
* Multi-column layouts
* Labels visually positioned far from their values
* Formatting inconsistencies
* OCR imperfections

Regex-based extraction depends on **positional and textual proximity** between labels and values. After conversion, this proximity is frequently lost, causing regex rules to fail or produce incorrect extractions.

For this reason, a more flexible and context-aware extractor—**an LLM**—was chosen. LLMs can interpret meaning, handle noisy text, and adapt to variations in document structure.

### **3.2 Extraction Plan and System Prompt**

To ensure deterministic, consistent, and accurate extraction, the La Source team designed a **Document Extraction Plan**. For each document type (e.g., *CADESP*, *IBGE – Comprovante de Entrega*, *CTM*, etc.), the plan defines:

* Required fields
* Field descriptions
* Expected data types
* Structural organization of the JSON output

This plan is provided to the LLM alongside:

* A **system prompt** that defines the extraction rules, JSON schema expectations, error-handling instructions, and behavioral constraints.
* The **raw text** generated during the PDF-to-text stage.

Providing these components together allows the LLM to work with minimal ambiguity and reduces hallucinations by anchoring the model to strict extraction specifications.

### **3.3 Request Strategy and Context Window Optimization**

The notebook sends **one request per file**, each containing:

1. The **text content** extracted from the PDF
2. The **extraction plan** corresponding to that specific document type
3. The **system prompt** defining global extraction rules

This approach ensures:

* Optimal use of the LLM's **context window**
* Isolation between documents (avoiding cross-contamination of fields)
* Lower probability of hallucination or schema drift
* Easier debugging if a specific document fails

By limiting each request to only the relevant inputs, the model performs consistently and within context constraints.

### **3.4 Output Monitoring and JSON Aggregation**

Each LLM response produces a **structured JSON object** representing one processed file. The notebook aggregates these outputs into a master JSON file located at:

```
/2025-2B-T14-SI08-G04/src/json_extractor_output/data.json
```

This file contains two main arrays:

* **`processed_files: []`**
  A list of all files that have been processed by the LLM.
* **`data: []`**
  Each entry is the fully structured JSON extracted from a processed document.

This consolidated file acts as the **intermediate layer** between extraction and ingestion into the Data Warehouse.

# Load

## **4. ClickHouse Population**

After completing data extraction and transformation, the final stage of the ETL pipeline is loading the processed documents into the ClickHouse Data Warehouse. This step involves inserting structured metadata into dimensional tables and storing the full extracted content in the fact table.

## **4.1 Data Warehouse Architecture Overview**

The Data Warehouse follows a **dimensional model** consisting of:

* **One fact table:** `fact_document`
* **Four dimension tables:** `dim_client`, `dim_document_type`, `dim_time`, and `dim_file`

This design captures both the **stable attributes** (e.g., client, document type, ingestion timestamp) and the **highly variable content** extracted from different document types.

### **EAV Pattern for Document Content**

To support many heterogeneous document formats—such as CADESP, CRC, CTM, XML invoices, SPED Fiscal, and others—the fact table uses a flexible structure:

* The column `data_value` is a `Map(String, String)`
* Each key–value pair represents a field extracted from the document

This implements an **Entity–Attribute–Value (EAV)** pattern, enabling the warehouse to store any document schema without altering table definitions.


### **4.2 Dimensional Tables**

#### **dim_client**

Stores client-level identifiers obtained from the extracted data (CNPJ/CPF, business name).
Referenced in the fact table through `client_id`.

#### **dim_document_type**

Defines the type of document (e.g., CADESP, CTM, IBGE), its expected schema, and file format.
Referenced through `document_type_id`.

#### **dim_time**

Stores calendar attributes derived from the document’s main date (issue date, delivery date, etc.).
Referenced through `time_id`.

#### **dim_file**

Captures metadata about the physical file (filename, source, file type, ingestion timestamp).
Referenced through `file_id`.

![alt text](clickhouse_schema.png)

### **4.3 fact_document (Fact Table)**

Each processed document becomes one row in `fact_document`, containing:

* Foreign keys to all dimensions
* A `Map<String, String>` with field-level extracted content
* `raw_identifier` (e.g., certidão number, access key)
* Status metadata and timestamps

This structure centralizes all document-level data in a single analytic entity.


### **4.4 ETL Loading Logic**

The loading script performs three major operations:

#### **4.4.1. Data Normalization**

Helper functions prepare extracted data for warehouse insertion:

* `clean_key()` — normalizes field names (removes accents, spaces, punctuation)
* `parse_br_date()` — converts Brazilian date formats into Python `date` objects
* `sanitize_map_value()` — ensures all map values are stored as strings (required by ClickHouse)

#### **4.4.2. Dimension Resolution**

For each document in the JSON output:

* **Client Dimension:** `get_or_create_client()` extracts identifiers (CNPJ/CPF) and creates or retrieves the client record.
* **Time Dimension:** `get_or_create_time()` ensures the appropriate calendar record exists.
* **File Dimension:** `get_or_create_file()` stores metadata for the source file.
* **Document Type Dimension:** Retrieved through a cached lookup for performance.


#### **4.4.3. Fact Insertion**

The script then:

1. Converts all extracted fields into a string-based key-value map
2. Builds a `FactDocument` instance containing:

   * Dimension references
   * Map content
   * Metadata (`status`, `raw_identifier`)
3. Inserts each document into ClickHouse, committing in batches for safety

The process continues until all documents in `data.json` are inserted.

### **4.5 Summary**

This final step completes the ETL pipeline by:

* Structuring all metadata in dimension tables
* Storing document content flexibly using the EAV pattern
* Ensuring the Data Warehouse can support any new document type without schema changes
* Preserving traceability from source file → extracted content → warehouse record
