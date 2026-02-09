# 1. Strategic Data Visualization and Explainability

## 1.1 Introduction


&emsp;This artifact presents the **Strategic Data Visualization** developed for the **SKZ Oberle** project.  
Its primary objective is to transform structured financial data into **clear, persuasive, and ethical visual narratives** that support strategic decision-making.


&emsp;The visualization process followed the complete analytical pipeline — from **raw ERP exports** to **cleaned, structured, and visualized datasets** — and focused on turning numerical information into **business insights** that communicate **what is happening, why it matters, and how it impacts management decisions**.


&emsp;The final deliverable is a **financial storytelling dashboard**, combining four visuals that progressively reveal the company’s financial dynamics:  
- Expense trends,  
- Supplier dependency,  
- Revenue concentration, and  
- Liquidity balance.  


&emsp;Each visualization was designed with a focus on **clarity, transparency, and ethical responsibility**, ensuring that the presented data both informs and influences stakeholders in a truthful way.


## 1.2 Data Scope & Rationale

**Data Sources Used:**
- `rpt_contas_a_pagar` – represents payables (amounts, vendors, due dates, and payment dates).  
- `rpt_contas_a_receber` – represents receivables (partners, values, and payment dates).  

**Rationale:**  

&emsp;These two datasets were selected because they reveal the company’s **financial heartbeat** — how money flows out (expenses) and comes in (revenue).  
By analyzing both, we can assess **liquidity, concentration risks**, and **dependence levels**.  
Although other datasets (like logistics or CTEs) exist, they were excluded to maintain **narrative focus** and **data reliability**, considering the limited time and data volume available for this sprint.


## 1.3 From Raw Data to Visualization

The data underwent a structured transformation pipeline:

| Stage | Description | Output |
|-------|--------------|---------|
| **Raw (Bronze Layer)** | Extraction from ERP/CSV files | Unstructured payables and receivables data |
| **Processed (Silver Layer)** | Cleaning and standardization (dates, names, categories) | Tabular data ready for queries |
| **Analytical (Gold Layer)** | Aggregation by month, vendor, and partner | Consistent metrics for visualization |
| **Visualization Layer** | Rendered charts with Canva (validated by instructors) | Final strategic storytelling graphics |

This logical process ensures **traceability** and **integrity**, every insight shown in the visualizations can be traced back to its original data source.


## 2. Business Questions

| ID | Business Question | Intended Insight |
|----|-------------------|------------------|
| Q1 | How have company expenses evolved over the past year? | Detect expense peaks and possible cost anomalies. |
| Q2 | Which suppliers concentrate the majority of expenses? | Identify supplier dependency and negotiation risks. |
| Q3 | Which partners generate most of the company’s revenue? | Reveal income concentration and diversification level. |
| Q4 | What is the company’s overall financial balance? | Evaluate liquidity and overall financial health. |

These questions guided the creation of each visualization and shaped the narrative progression from **operational expenses** to **strategic financial balance**.


## 3. Key Metrics & Visual Encodings

| Metric | Description | Visualization Type | Reason for Choice |
|---|---|---|---|
| **Monthly Expenses** | Total payables per month | **Line Chart** | Line charts highlight time-based evolution and peaks. |
| **Supplier Concentration** | Percentage of total expenses per supplier | **Bar Chart** | Bars enable precise comparison across entities. |
| **Receivables Distribution** | Share of total income per partner | **Donut Chart** | Donut charts clearly show proportional revenue sources. |
| **Financial Balance** | Receivables vs. Payables (liquidity) | **Comparative Bar Chart** | Enables quick side-by-side assessment of inflows vs. outflows. |

###  Color Palette (validated with the partner)
| Role | Color | Meaning |
|------|--------|----------|
| Primary | Orange (differents types) | Highlights expenses and action-oriented data |
| Secondary | Deep Blue (differents types) | Represents stability and receivables |


All visuals maintain this palette for **aesthetic coherence and perceptual clarity**.


## 4. Financial Storytelling – 4 Charts Narrative


&emsp;The dashboard was built with a **progressive storytelling structure**, guiding the viewer through a logical and persuasive journey from **cost identification** to **financial strength**.


###  Chart 1 – Monthly Expenses Evolution (1-Year Period)

<div align="center">
<sub>Figure 1 - Monthly expenses evolution</sub>
<img src="../../assets/line-chart.png" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>

**Objective:**  

&emsp;Show how the company’s payables evolved over time and detect anomalies or seasonality in expense patterns.

**Why a Line Chart:**  

&emsp;It effectively communicates variation over time and highlights turning points — ideal for observing spikes or stabilization trends.

**Insight:**  

&emsp;The highest volume of payables occurred in **May 2022**, reaching approximately **R$1.6 million**.  
Given the limited dataset, this was the most conclusive pattern, possibly indicating a **seasonal or extraordinary cost peak**.

**Decision Impact:**  

&emsp;Encourages management to **investigate specific contracts or operations** during May 2022 and prepare financial reserves for similar future peaks.


###  Chart 2 – Biggest Suppliers per Participation in Expense

<div align="center">
<sub>Figure 2 - Biggest suppliers per participation in expense</sub>
<img src="../../assets/bar-chart.png" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>

**Objective:**  

&emsp;Identify the vendors responsible for the majority of expenses, exposing potential dependency risks.

**Why a Bar Chart:**  

&emsp;Bars allow accurate, proportional comparison of values and highlight dominance visually.

**Insight:**  

&emsp;The supplier **American Hosp Dist Ltda** accounts for **55.1%** of total payables — revealing a **high concentration risk**.  
This dependency can compromise financial flexibility and negotiation leverage.

**Decision Impact:**  

&emsp;Recommends **supplier diversification** and **renegotiation** with the dominant vendor to mitigate dependency risks.


###  Chart 3 – Percentage Distribution of Receivables by Partner

<div align="center">
<sub>Figure 3 - Percentage distribution of receivables by partner</sub>
<img src="../../assets/donut-chart.png" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>

**Objective:**  

&emsp;Show which business partners generate the most revenue and evaluate the company’s dependence on limited sources.

**Why a Donut Chart:**  

&emsp;It visually represents “part-to-whole” relationships, effectively illustrating income concentration.

**Insight:**  

&emsp;The partner **Ticket** contributes **33.8%** of total receivables, indicating **strong reliance on a few revenue channels**.  
This mirrors the concentration seen in expenses and points to a **strategic vulnerability**.

**Decision Impact:**  

&emsp;Suggests developing **new commercial partnerships** to balance the income base and reduce revenue risk.


###  Chart 4 – Receivables vs Payables Balance

<div align="center">
<sub>Figure 4 - Receivables vs Payables balance</sub>
<img src="../../assets/comparative-bar-chart.png" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>

**Objective:**  

&emsp;Compare total receivables and payables to assess liquidity and overall financial health.

**Why Comparative Bars:**  

&emsp;Side-by-side bars make it easy to visually compare magnitudes and perceive surplus or deficit instantly.

**Insight:**  

&emsp;Receivables total **R$3.4M**, while payables total **R$2.2M**, resulting in **R$1.2M in liquidity**.  
This indicates **positive cash flow and financial stability**.

**Decision Impact:**  

&emsp;Confirms that SKZ Oberle maintains **solid liquidity**, supporting informed planning and sustainable operations.


## 5. Explainability & Ethical Visualization Design

### 5.1 Transparency and Clarity

All visuals adhere to ethical visualization principles:
- **Axes start at zero** and maintain equal intervals.
- **No exaggeration of differences** through scale distortion.
- **Consistent color usage** to ensure interpretability.
- **No hidden data** — every chart is traceable to the original dataset.

### 5.2 Ethical vs. Misleading Example

| Ethical Practice | Misleading Practice |
|------------------|--------------------|
| Full axis scale, accurate proportions | Truncated axis exaggerating minor variations |
| Balanced colors (orange vs. blue) | Aggressive color contrast implying false urgency |
| Clear labels and legends | Missing labels leading to confusion |


&emsp;These design standards ensure **trustworthy communication** and distinguish between informative visualization and data manipulation.


## 6. Limitations and Future Work


&emsp;While this storytelling provides a consistent and persuasive overview, it uses a **limited time window (1 year)** and **partial financial data**.  
In future sprints, the project will expand to include a dataAPP with a dashboard for more clear and interactive visualizations


## 7. References

- DAMARLA, Praveen; LAKSHMI, P. *Storytelling with Data: How Narrative Drives Data-Driven Decisions.* International Journal of Data Science, v.4, n.2, p.45–58, 2021.  
- KNAFLIC, Cole Nussbaumer. *Storytelling with Data: A Data Visualization Guide for Business Professionals.* Wiley, 2015.  
- FEW, Stephen. *Show Me the Numbers: Designing Tables and Graphs to Enlighten.* Analytics Press, 2012.


