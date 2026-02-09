# 1. Market and Risk Analysis Workbook

### 1.1. Value Proposition Canvas
&emsp;The Value Proposition Canvas (VPC) is a tool that aligns what a solution offers with what its users truly need. It maps how users’ main activities, challenges, and desired outcomes connect to the project’s products, pain relievers, and gain creators. In this project, the VPC clarifies how SKZ Oberle’s service delivery model (accounting, financial BPO, and tax advisory) can be supported by a governed data foundation that increases trust, reduces rework, and improves scalability.
The figure below presents the visual canvas, followed by a detailed explanation of each component.

<div align="center">
<sub>Figure 1 - Value Proposition Canvas</sub>  
<img src="../../assets/vpc.png" width="100%" >  
<sup>Source: Material produced by the authors (2025).</sup>  
</div>

#### **Customer Segment (current state – without the solution)**

**Customer Jobs**: represent what users need to accomplish to perform their work effectively (operational, analytical, and strategic).  
- **Deliver accurate accounting and financial operations:** Ensure reliable records and routine deliverables to support period closing and client reporting.  
- **Maintain control over Financial BPO routines:** Track and follow up payables/receivables and cash-flow related routines with consistency and timeliness.  
- **Support compliance and advisory work:** Validate information used for tax/compliance obligations and consultancy recommendations.  
- **Provide holistic client guidance:** Connect accounting, financial, and tax perspectives to explain what is happening and what should be prioritized.

**Pains**: describe the main obstacles and inefficiencies that hinder users’ ability to complete their jobs accurately and on time.  
- **Fragmented sources and formats:** Information is dispersed across tools and files, making consolidation and validation costly.  
- **High effort to confirm “what is true”:** Teams spend time checking completeness, consistency, and definitions before trusting numbers.  
- **Inconsistent structures and KPI definitions:** Differences in classifications and calculations create rework and conflicting outputs.  
- **Limited scalability under deadlines:** As the client portfolio grows, manual validation and fragmented views increase cycle time and delivery risk.

**Gains**: reflect the positive outcomes users expect once the situation is improved (desired outcomes).  
- **Trusted, integrated view of each client:** A consistent picture connecting financial/accounting/tax context for decision and explanation.  
- **Faster closing and faster client response:** Shorter cycles to deliver and answer questions with confidence.  
- **Standardized KPIs and comparability:** Consistent definitions enable portfolio analysis and prioritization.  
- **More strategic delivery:** Shift from operational reporting to proactive insights and recommendations.

#### **Value Proposition (future state – with the solution)**

**Products and Services**: these are the tangible elements offered by the project that create value for users.  
- **Automated ingestion & extraction:** Transforms heterogeneous inputs (e.g., PDFs, spreadsheets, exports) into standardized, queryable outputs.  
- **Governed analytical layer (Data Warehouse + Data Cube):** Curated tables/views designed for consistent reporting and analysis across clients and periods.  
- **Consumption layer for decision and investigation:** Decision-oriented views (e.g., executive overview, client analysis, data exploration) enabling drill-down and export.

**Pain Relievers**: explain how the solution mitigates the identified challenges.  
- **Reduces manual validation and rework:** Automation and curated datasets decrease repetitive consolidation cycles.  
- **Standardizes structures & KPI logic:** Consistent naming, mappings, and calculation rules reduce conflicting indicators.  
- **Adds built-in validation and traceability:** Quality/completeness indicators and issue flags help detect problems before deadlines.  
- **Improves governance and compliance readiness:** Controlled access and traceability reduce operational and compliance risk.

**Gain Creators**: describe how the project generates new value beyond problem-solving.  
- **Enables holistic insights:** Connects signals across accounting, finance, and tax into a coherent narrative for clients.  
- **Supports portfolio-level monitoring:** Makes it easier to identify exceptions, patterns, and priorities across clients.  
- **Builds foundation for advanced analytics:** Governed data accelerates future improvements and scalable analytical use cases.

&emsp;Overall, the Value Proposition Canvas highlights how the delivered solution supports SKZ Oberle’s core service delivery needs while enabling scalability and stronger client impact. By connecting current pains and desired outcomes with concrete solution components, the project ensures alignment between business goals and the data foundation delivered.

### 1.2 Market Sizing (TAM, SAM, SOM)

#### Introduction
This section estimates the Total Addressable Market (TAM), the Serviceable Available Market (SAM), and the Serviceable Obtainable Market (SOM) for SKZ Oberle’s accounting, tax, and financial BPO services across Brazil, Portugal, and Spain. The primary market sizing unit is the **number of active companies**, complemented by an **indicative value estimate** using ARPU references.

---

### TAM (Total Addressable Market)

**Definition.** TAM represents the total universe of active companies in the selected geographies, regardless of size, regime, or service complexity.

#### TAM Quantification (No. of Companies)

| Country | Official Source (Referenced) | TAM (Total Active Companies) |
| :--- | :--- | ---: |
| **Brazil** | Mapa de Empresas (Q2 2025) | 24,485,154 |
| **Portugal** | Pordata (2023) | 1,510,274 |
| **Spain** | INE (2024) | 3,255,276 |
| **Total** |  | **29,250,704** |

#### TAM Value Estimation (Aggregated Analysis)
This is an indicative estimate of annual market value across segments, including segments SKZ Oberle does not target (e.g., MEIs and large enterprises).

| Country | Market Segment | No. of Companies | Annual ARPU (USD - Estimate) | Annual Value (USD) |
| :--- | :--- | ---: | ---: | ---: |
| **Brazil** | SMEs targetable (ME+EPP+Medium) | 10,567,546 | ≈ 1,777.14 | 18.78B |
| **Brazil** | MEI (Excluded) | 12,844,310 | ≈ 220 | 2.84B |
| **Brazil** | Large (Excluded) | 100,000 | ≈ 48,000 | 4.80B |
| **Brazil** | Others (Excluded) | 973,298 | ≈ 200 | 0.19B |
| ***Brazil Subtotal*** |  | **24,485,154** |  | **26.61B** |
| **Portugal** | SMEs | 1,508,724 | ≈ 3,844.31 | 5.80B |
| **Portugal** | Large (Excluded) | 1,550 | ≈ 48,000 | 0.07B |
| ***Portugal Subtotal*** |  | **1,510,274** |  | **5.87B** |
| **Spain** | SMEs | 3,251,076 | ≈ 3,924.85 | 12.76B |
| **Spain** | Large (Excluded) | 4,200 | ≈ 48,000 | 0.20B |
| ***Spain Subtotal*** |  | **3,255,276** |  | **12.96B** |
| **Total (TAM)** |  | **29,250,704** |  | **≈ 45.44B** |

---

### SAM (Serviceable Available Market)

**Definition.** SAM is the **smart subset of TAM** that SKZ Oberle can realistically serve based on its current operating model and serviceability constraints (delivery capacity, operational reach, and ability to sustain service quality).

**Serviceability rule applied (explicit).**
- SKZ Oberle currently operates with clients in **Brazil and Portugal** (and no current client base in Spain in the provided data).  
- Therefore, **Spain remains in TAM (strategic market)**, but is excluded from **SAM in this cycle** because serviceability depends on execution of market entry and dedicated delivery capacity.

#### SAM Quantification (No. of Serviceable Companies)

For this project, SAM is scoped to the company segments aligned with SKZ’s positioning (SMEs), excluding MEIs and large enterprises.

| Country | SAM Definition | SAM (No. of Companies) |
| :--- | :--- | ---: |
| **Brazil** | SMEs targetable (ME + EPP + Medium) | **10,567,546** |
| **Portugal** | SMEs | **1,508,724** |
| **Total (SAM)** |  | **12,076,270** |

#### Go-to-Market SAM (Brazil – São Paulo, value estimate)
To support a realistic near-term sizing, we also present a São Paulo go-to-market view (SP), using ARPU references from local accounting fee schedules.

| Segment and Main Tax Regime | Estimated Client Base (SP) | Estimated Avg Annual ARPU (R$) | Annual Market Value (R$) |
| :--- | ---: | ---: | ---: |
| **Microenterprise (ME) - Simples Nacional** | 1,200,000 | 5,832 | 6.9984B |
| **EPP - Simples Nacional** | 400,000 | 13,464 | 5.3856B |
| **Medium (proxy) - Presumed or Real** | 150,000 | 48,000 | 7.2000B |
| **TOTAL (SP Go-to-Market SAM)** | **1,750,000** | - | **19.5840B** |

> Note: This SP table is a **go-to-market view** used to anchor a realistic near-term serviceable slice in Brazil. It does not replace the broader Brazil SAM company count.

---

### SOM (Serviceable Obtainable Market)

**Definition.** SOM is the portion of SAM SKZ Oberle can realistically obtain in the near term, constrained by **delivery capacity** (onboarding, operational bandwidth, and ability to maintain service quality).

#### SOM (Capacity-anchored)
Given:
- **Current base:** 1,210 active clients (1,200 Brazil; 10 Portugal)
- **Near-term capacity target:** 2,500 clients (stated goal)

We define SOM as the **capacity-based obtainable client base** within SAM.

| Metric | Value |
| :--- | ---: |
| Current clients | 1,210 |
| Capacity-based SOM (target clients) | 2,500 |
| SOM penetration vs SAM (2,500 / 12,076,270) | ≈ 0.0207% |

#### SOM Value Estimation (illustrative, to be validated with actual billing data)
We estimate revenue scale using your existing **Core SME ARPU proxy** (Brazil) as an order-of-magnitude reference.

- **Weighted ARPU (Core SME Brazil proxy):** ~R$ 24,106 / year

| Scenario | Clients | ARPU Proxy (R$/year) | Estimated Annual Revenue (R$) |
| :--- | ---: | ---: | ---: |
| Current (Brazil only) | 1,200 | 24,106 | 28.93M |
| Capacity SOM (target) | 2,500 | 24,106 | 60.27M |

---

### Conclusion

- **TAM (Brazil + Portugal + Spain):** **29.25M companies**, with an indicative annual value of **≈ $45.44B** (ARPU-based estimate).  
- **SAM (serviceable now):** **Brazil + Portugal SMEs = 12.08M companies** (Spain excluded from SAM in this cycle due to lack of current serviceability evidence).  
- **SOM (obtainable):** anchored to **capacity**, moving from **1,210 clients** toward **2,500 clients**, representing **≈ 0.0207%** penetration of SAM and an indicative revenue scale of **~R$ 60M/year** (proxy-based; to be validated with actual billing data).

---

### 6. Data Sources (URLs)

1.  **Fee Schedule (Brazil):** ASSCON (2025) and SESCON
    * `https://asscon.org.br/wp-content/uploads/2025/01/Tabela-de-Honorarios-Contabeis-de-2025.pdf`
    * `https://sescon.org.br/wp-content/uploads/2024/10/PESQUISA-PRECOS-E-SERVICOS-ERRATA.pdf`
2.  **Price Survey (Portugal):** Zaask (Marketplace Data)
    * `https://www.zaask.pt/quanto-custa/contabilidade-organizada`
3.  **Market Report (Spain):** Wolters Kluwer (Barómetro de la Asesoria 2025)
    * `https://www.wolterskluwer.com/es-es/news/barometro-asesoria-2025-retos-despacho-profesional`
4.  **Price Survey (Spain):** EBetterBooks (Market Analysis)
    * `https://ebetterbooks.com/es/el-precio-de-los-servicios-de-contabilidade-en-espana/`
5.  **Map of Companies in Brazil** GovBr
    * `https://www.gov.br/empresas-e-negocios/pt-br/mapa-de-empresas/boletins/mapa-de-empresas-boletim-2o-quadrimestre-2025.pdf`
    * `https://www.gov.br/empresas-e-negocios/pt-br/mapa-de-empresas/painel-mapa-de-empresas`
6.  **Companies by Size in Portugal** PORTDATA (2023)
    * `https://www.pordata.pt/pt/estatisticas/empresas/caracterizacao-e-demografia/empresas-por-dimensao`
    * `https://www.pordata.pt/pt`
7.  **Active Companies** INE, Instututo Nacional de Estadística
    * `https://www.ine.es/jaxiT3/Tabla.htm?t=39375&L=0`

## 1.3 Risk Matrix

&emsp;This section presents the Risk Matrix for the SKZ Oberle Data Foundation Project. Its purpose is to identify potential risks that may affect delivery, assess their probability and impact, and define practical mitigation actions aligned with the project scope and sprint-based execution. As a reference, the structure follows standard risk management practices commonly described in PMBOK (risk identification, qualitative assessment, and response planning), adapted to the context of this project.

&emsp;Risks are categorized into four dimensions: **Team**, **Technology**, **Complexity**, and **Operational**. Each risk includes a probability score (1–5), an impact score (1–5), an accountable role, and a mitigation/response plan.

> **Scale note:** Probability uses five levels mapped to the heatmap (1=10%, 2=30%, 3=50%, 4=70%, 5=90%).  
> Impact uses five levels (1=Very Low, 2=Low, 3=Moderate, 4=High, 5=Very High).

<div align="center">
<sub>Figure 2 - Risk Matrix</sub>  
<img src="/assets/risk-matrix.png" width="100%" >  
<sup>Source: Material produced by the authors (2025).</sup>  
</div>

### Risk Matrix Table

| ID | Risk Description | Category | Probability (1–5) | Impact (1–5) | Responsible | Mitigation / Response Plan |
|----|------------------|----------|-------------------|--------------|-------------|----------------------------|
| R1 | **Workstream misalignment** across pipeline/DWH/app/documentation may delay integration near sprint deadlines. | Team | 5 | 3 | Scrum Master / PM | Weekly integration checkpoints; define clear interfaces (schemas/view names/expected outputs); track dependencies explicitly. |
| R2 | **Data Cube model may require iteration** to match extracted fields and reporting needs, causing adjustments late in the project. | Complexity | 4 | 2 | Data Architecture | Evolve the model incrementally; version each iteration; validate core KPIs against consumption views early to reduce rework. |
| R3 | **ETL stack learning curve** (document processing, pipelines, DW, consumption layer) may slow implementation. | Team | 4 | 4 | Tech Lead / Dev Team | Split tasks by components; short internal walkthroughs; keep a “known-good” end-to-end reference run to avoid rework. |
| R4 | **Extraction/integration inconsistencies** across document templates and sources may compromise reliability of analytics outputs. | Technology | 4 | 5 | Data Engineering | Schema/field validation; coverage logging; incremental testing with template variants; define fallbacks for critical fields. |
| R5 | **Partner review latency** may delay sign-off and reduce time available for final improvements. | Operational | 3 | 2 | Stakeholder Mgmt | Timebox reviews; send short validation questions; share prototypes early; proceed with documented assumptions when needed. |
| R6 | **Docker/Compose setup issues** may block reproducible runs and delay deployment/hand-off. | Technology | 3 | 3 | DevOps Owner / Dev Team | Pin dependencies; keep setup minimal; validate clean run on multiple machines; document a single-command run. |
| R7 | **Missing/ambiguous field definitions** may delay data mapping and KPI interpretation. | Operational | 3 | 4 | PM + Data Architecture | Maintain data dictionary + assumptions log; confirm definitions in short checkpoints; version mapping changes. |
| R8 | **Late or unavailable sample data** may block ingestion validation and end-to-end testing. | Operational | 3 | 5 | PM / Stakeholder Mgmt | Request a minimum “validation pack” early; keep synthetic samples to continue development while awaiting partner inputs. |
| R9 | **Unclear access rules for sensitive data** may create compliance/confidentiality risk during development and demos. | Technology | 2 | 5 | PM + Tech Lead | Least-privilege access; avoid unnecessary identifiers; mask/anonymize samples when possible; document access rules for the project environment. |

### Summary of Probability and Impact

- **Highest Risks (priority attention):** R4, R3, R1, R8 (higher combined probability and/or impact; may affect delivery timeline and output reliability).  
- **Medium Risks:** R7, R9, R6 (manageable with governance, validation discipline, and reproducibility practices).  
- **Lower Risks:** R2, R5 (limited impact and/or probability, controllable through incremental validation and stakeholder management).

&emsp;The Risk Matrix supports proactive decision-making by making key delivery and quality risks explicit, assigning accountability, and defining practical response actions aligned with the project scope and sprint execution.

### Reference

MILLER, George; DUNN, Patricia. **Project Risk Management in Data Engineering Environments.** *International Journal of Information Systems and Project Management*, v. 9, n. 1, p. 22–40, 2022.
