# **TECHNICAL REPORT – CLOUD ETL ARCHITECTURE FOR SKZ OBERLE**

## **1. Introduction**

SKZ Oberle, a well-established company in the accounting sector with over 80 years of operation, faces challenges related to the processing, organization, and analysis of accounting documents from its base of approximately 1,400 clients. The dispersed storage of these documents hinders analysis, internal automation, and the development of artificial intelligence products for operational and strategic support.

In this context, a scalable ETL (Extract, Transform, Load) architecture was developed using Amazon Web Services (AWS) technologies. The solution integrates document capture, OCR processing, extraction by language models (LLM), and final storage in a ClickHouse database (for high-performance analytical queries). The pipeline is fully orchestrated by Apache Airflow and executed in Docker containers hosted on a single EC2 instance with GPU support.

## **2. Project Objectives**

### **2.1 General Objective**

Build a cloud architecture capable of processing accounting documents at scale, transforming unstructured data into analytical and relational inputs, with guarantees of confidentiality, traceability, and scalability.

### **2.2 Specific Objectives**

1. Centralize document ingestion through a dedicated module in the processing instance, orchestrated via Airflow.
2. Create an automated pipeline for OCR, semantic extraction via LLM, and transformation to star schema.
3. Make processed data available in a dedicated external service for OLAP (ClickHouse) for fast analysis and in RDS for relational queries.
4. Ensure privacy and compliance by keeping all data and inferences within the SKZ-controlled infrastructure on AWS.
5. Enable horizontal scalability using EC2 Auto Scaling to handle volume spikes in document processing.

## **3. Data Volume and Scalability Requirements**

### **3.1 Daily Volume Estimate**

- **Clients:** 1,400
- **Documents/data per client:** 500 MB/day
- **Daily total:**
  [
  1,400 \times 500\,MB = 700\,GB/day
  ]

### **3.2 Monthly Volume and Storage**

- **Processed Volume (Throughput):** ~21 TB/month (input flow).
- **S3 Storage (Footprint):** ~2.1 TB (considering 3-day retention policy for raw data in the Landing Zone).
- **Analytical Storage (ClickHouse):** Cumulative growth (5-year history).

This characterizes a **high throughput** environment, but with optimized S3 storage via Lifecycle Policies.

## **4. Solution Architecture**

Below is the architecture overview, according to the base diagram provided:

<img src="../../assets/skz.drawio.png">

### **4.1 Main Components Description**

#### **4.1.1 Amazon S3 – Landing Zone (Temporary)**

- Stores PDFs received from multiple sources.
- Acts as a transition area (Staging Area) with short retention (e.g., 3 to 7 days).
- Contains three layers:

  - `raw/` – Original PDFs
  - `ocr/` – Extracted text
  - `json/` – Structured data via LLM

#### **4.1.2 EC2 g5.xlarge Instance – Processing Core**

Runs simultaneously:

- Apache Airflow (orchestrator)
- Ingestion Container
- OCR Container
- LLM Container (Gemma model, vLLM or Ollama)
- Transform & Load Container
- ClickHouse Client Container (Ingestion driver only)

The A10G GPU is used in the language model inference stage.

#### **4.1.3 Relational Database – Amazon RDS PostgreSQL**

- Stores structured data in star schema:

  - Dimensions: Clients, Time, Document Type, etc.
  - Facts: Financial indicators, extracted values, accounting metrics

- Serves as a reliable source for integrations and systemic queries.

#### **4.1.4 Analytical Database – ClickHouse (External)**

- Hosted externally to the processing instance on a Dedicated EC2 (ClickHouse Server).
- Specialized in fast analytical queries.
- Useful for dashboards, BI, aggregated indicators, and data exploration.

## **5. ETL Flow**

### **5.1 Step 1 – Ingestion (Extract)**

1. SKZ's internal sources send PDFs to the S3 bucket.
2. Airflow (via Sensor) detects new files in the `raw/` folder and starts the processing DAG, passing the file path as a parameter.

### **5.2 Step 2 – Transformation (Transform – OCR and LLM)**

1. **OCR Module:** Airflow triggers the OCR container, which receives the file, converts the PDF to text, and saves the result in `ocr/`.
2. **LLM Module:** After successful OCR, Airflow triggers the LLM container (Gemma), passing the extracted text. The model generates a structured JSON that is saved in `json/`.

### **5.3 Step 3 – Loading (Load)**

1. Airflow executes the Transform & Load module to normalize the JSONs.
2. The module inserts the final information into:

   - ClickHouse (external analytical service)
   - RDS PostgreSQL (relational database)

## **6. Security and Compliance**

- All processing occurs **within the AWS VPC**, without sending data to external services.
- Access control based on IAM and S3 policies.
- Encryption at rest (S3, EBS, and RDS) and in transit (TLS).
- LLM execution in isolated environment (EC2 GPU), eliminating data leakage risks.

## **7. Cost Analysis (Conservative Scenario)**

### **7.1 Assumptions**

- Region: **us-east-1**
- 24×7 Operation
- No lifecycle optimizations (worst case, for academic purposes)

### **7.2 Estimated Monthly Costs**

_Note: Values based on AWS Calculator with Savings Plan (3 years, No Upfront) for EC2 instances and Multi-AZ configuration for RDS._

| Component                         | Detail                   | Monthly Cost   |
| --------------------------------- | ------------------------ | -------------- |
| **S3 Standard**                   | 2.1 TB (3-day retention) | **US$ 49.46**  |
| **EC2 g5.xlarge (AI Pipeline)**   | 3-year Savings Plan      | **US$ 396.57** |
| **EC2 m6i.xlarge (ClickHouse)**   | 3-year Savings Plan      | **US$ 111.08** |
| **RDS PostgreSQL (db.t3.medium)** | Multi-AZ, 100GB Storage  | **US$ 169.00** |

### **Estimated monthly total:**

[
49.46 + 396.57 + 111.08 + 169.00 \approx \textbf{US$ 726.11/month}
]

### **7.3 Annual and 5-Year Costs**

| Period      | Total cost  |
| ----------- | ----------- |
| **1 year**  | ~US$ 8,713  |
| **5 years** | ~US$ 43,566 |

## **8. Conclusion**

The proposed architecture meets SKZ's main requirements: scalability, advanced document processing, data governance, confidentiality, and preparation for future AI products. Although the projected monthly cost (~US$ 726) is compatible with high-volume corporate solutions, there are significant optimization opportunities — especially via S3 lifecycle policies and EC2 instance type adjustments according to the actual workload profile.

The presented ETL pipeline establishes the foundation for a future **intelligent financial assistant**, adding strategic value to SKZ Oberle's operations.

# **COST ANALYSIS AND ECONOMIC VIABILITY OF ETL ARCHITECTURE – SKZ OBERLE**

## **1. Overview**

The analysis below estimates the monthly and annual cost of the proposed ETL architecture, considering a high-demand scenario (21 TB/month of processed data) and continuous operation of the processing server (EC2 GPU). The values were obtained based on public AWS Pricing references for the **us-east-1** region.

## **2. Monthly Cost Distribution**

### **Table – Share by Component**

| Component               | Monthly Cost | Share (%) |
| ----------------------- | ------------ | --------- |
| EC2 g5.xlarge (AI)      | US$ 396.57   | **54.6%** |
| RDS (Multi-AZ)          | US$ 169.00   | **23.3%** |
| ClickHouse (m6i.xlarge) | US$ 111.08   | **15.3%** |
| S3 Standard             | US$ 49.46    | **6.8%**  |
| **Total**               | **US$ 726**  | 100%      |

### **Interpretation**

- **The GPU is the main fixed cost**, responsible for more than half of the monthly investment.
- **S3 is the largest variable cost**, proportional to data volume.
- **RDS is the smallest component**, representing <5%.

## **3. Chart – Cost Distribution
```
EC2 AI (55%) ████████████████████████████
RDS (23%) ████████████
ClickHouse (15%) ████████
S3 (7%) ████
```