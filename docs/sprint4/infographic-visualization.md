# Infographic Visualization Artifact – SKZ Oberle DataApp

## 1. Infographic Deliverable inside the DataApp

&emsp;In Sprint 4, our infographics are designed inside the DataApp specifically to answer our personas Elisa (Financial analyst) and Henrique's (Director of operations) core problem: Elisa spends too much time hunting and reconciling information instead of analyzing it and Henrique receives incomplete or outdated information. Each main screen is built as an infographic-style view, with a clear headline, a small set of key metrics, focused charts, and contextual text, so that Elisa and Henrique can read it from top to bottom as a visual story that directly addresses their questions about data reliability, coverage, and client status. In other words, the DataApp itself becomes the infographic that helps them move from “Where is my data and can I trust it?” to “Now I can make a decision.”

&emsp;All of these views are powered by the same automated pipeline and Data Cube created in previous sprints: the app reads from the fact table and dimensions (client, time, document, etc.) and then presents the data in a way that helps our persona, Elisa, quickly understand data quality, coverage and potential issues.


### 1.1 Homepage

&emsp;The **Home** page serves as the strategic landing point for the La Source Data Platform. Rather than overwhelming users with data immediately, it acts as an infographic guide that orients both personas toward their specific needs and introduces the platform's value proposition.

<div align="center">
<sub>Figure X - Homepage</sub>
<img src="../../assets/sprint4/home.gif" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>
<br>

&emsp;The page opens with a visually striking gradient banner featuring SKZ Oberle branding and the headline "Transform Data Into Strategic Advantage." This immediately communicates the platform's mission and sets the professional tone.

&emsp;The core of the page features two dedicated persona sections side-by-side: **"For Analysts like Elisa Ferraz"** and **"For Directors like Henrique Morais."** Each section speaks directly to their pain points and presents the platform's benefits in language that resonates with their role. Elisa's section emphasizes moving "From Data Collector to Strategic Analyst," while Henrique's focuses on "From Static Reports to Dynamic Intelligence."

&emsp;Below the persona sections, three prominent navigation cards guide users to their appropriate starting point: **Executive Report** (strategic overview), **Client Analysis** (detailed investigation), and **Data Explorer** (comprehensive data access). Each card includes role recommendations and clear descriptions of when to use each section.

&emsp;The Home page concludes with platform overview metrics (data sources, processing speed, quality score) that build confidence in the system's capabilities, reinforcing the transformation message.

### 1.2 Executive Report – "Can we trust the data foundation?"
&emsp;The **Executive Report** is our main infographic for decision-makers. Its goal is to summarize the overall health of the ingestion and extraction process so Henrique and Elisa can judge whether analyses and reports are reliable.

&emsp;The page begins with a distinctive "Director's Note" callout in La Source blue, providing immediate context: "This dashboard provides a high-level view of data integrity and operational efficiency. Use the Quality Score to gauge the reliability of reports used for client churn analysis and expansion planning." This persona-specific guidance helps Henrique understand the strategic value immediately.

&emsp;At the center, a single horizontal "Quality Score" bar (0–100) works as the headline element, showing 94.2/100. It condenses multiple technical checks into one intuitive indicator that answers Henrique's first question: "Is the system under control or not?" Immediately below, four KPI cards show processed documents, success rate, and key completeness metrics. This middle layer provides a quick explanation of why the quality score is high or low.

&emsp;A grouped bar chart of “Field Completeness Rate” goes deeper into detail, highlighting critical fields such as CNPJ, social name, fiscal status, and issue dates. Users quickly see which attributes are most fragile in the dataset. Finally, a pair of annotated panels at the bottom -- “Detected Issues” and “Integrity” -- acts as a textual legend that translates technical checks into plain language (e.g., number of documents missing issue date, or confirmation that all rows are linked to a client and a time dimension).

<div align="center">
<sub>Figure X - Executive Report</sub>
<img src="../../assets/sprint4/executive_report.gif" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>
<br>

&emsp;This screen behaves as an infographic because it tells a complete story on its own: from a single score, to explanatory metrics, to detailed evidence.

### Client Analysis – “What is happening with this specific client?”
&emsp;The **Client Analysis** page is an infographic focused on a single client. Elisa selects a CNPJ from a drop-down and the entire screen reorganizes around that client, transforming the cube data into a narrative specific to one portfolio company.

&emsp;The page starts with a small identity block that shows the company name, CNPJ and current status. Just below, a row of client-level KPIs (total number of documents, last processed date, number of unique document types) answers Elisa’s operational questions: “Did we receive the new documents? Is this client up-to-date?”

&emsp;A donut chart shows the distribution of documents by type for that client (e.g., CADESP, CTM, SPED, XML). Next to it, a processing history chart plots processing events over time, making it easy to spot gaps or spikes in document flow. This visual pairing helps Elisa identify suspicious patterns without needing to run manual SQL queries.

&emsp;At the bottom, the “Document Details” section allows a drill-down: Elisa can select one document and see the extracted JSON fields alongside metadata such as the source file and processed timestamp. This is intentionally placed at the end of the page so the user first understands the overall picture and then moves into raw data only when needed.

<div align="center">
<sub>Figure X - Client Analysis</sub>
<img src="../../assets/sprint4/client_analysis.gif" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>
<br>

### 1.3 Data Explorer – "What does the full dataset look like?"
&emsp;The **Data Explorer** view is designed as a more technical infographic that still follows a clear top-down narrative. The page utilizes a tabbed interface ("Processed Documents," "Advanced Search," and "Dimension Tables") to organize different levels of data exploration while maintaining focus.

&emsp;The primary tab contains two complementary visualizations: a distribution by document type (pie/donut chart) and a "Top 10 Clients by document count" bar chart. Together, they provide a snapshot of how the workload is distributed across document classes and clients.

&emsp;Below the charts, a comprehensive table lists processed documents with key attributes (document type, client name, CNPJ, issue date, processed date, and status). This table is filterable and exportable to CSV, bridging Elisa's current Excel-heavy workflow with the new platform. For Henrique, this view demonstrates coverage and scale: he can see which clients contribute most to the workload and whether there are blind spots.

<div align="center">
<sub>Figure X - Data Explorer</sub>
<img src="../../assets/sprint4/explorer.gif" width="100%" >
<sup>Source: Material produced by the authors (2025)</sup>
</div>
<br>

## 2. Design and Analytical Rationale
### 2.1 Visual Storytelling and Layout

&emsp;Across all pages, we deliberately structure the layout as a **story from top to bottom**:

1. **Headline metric**: a single element that answers the main question quickly
(Quality Score for the system, or selected client name/status for client analysis).

2. **Supporting KPIs and charts**: a small set of visuals that explain why the headline looks good or bad.

3. **Detailed tables and raw data**: evidence and traceability for users who need to audit or debug.

&emsp;This hierarchy mirrors how our personas think. Henrique wants to know **“Are we safe?”** in one glance. Elisa needs to understand **“Where are the problems?”** and finally **“Which documents are causing them?”** The layout forces the app to tell that story in a consistent order every time.

&emsp;We reuse the same visual patterns across pages: summary KPI cards, charts with clear titles, and expandable detail sections. This consistency reduces cognitive load: once Elisa understands one page, she can easily interpret another.

### 2.2 From Dashboards to Infographic Thinking
&emsp;In previous sprints, our charts were more isolated dashboard components. In Sprint 4 we re-designed them using an **infographic mindset**:

* Each page has a **single narrative focus**

    * Home → "Platform orientation and persona guidance"

    * Executive Report → "Data quality and system reliability"

    * Client Analysis → "Complete picture of one client's documents"

    * Data Explorer → "Coverage and distribution of the whole dataset"

* Titles and subtitles are written as sentences, not just labels (“Field Completeness Rate – Top Critical Fields”, “Deep dive into client data”). This encourages interpretation and reminds users of what they are looking at.

* Critical information is reinforced with textual annotations (“Detected Issues”, “Integrity”) rather than relying only on chart shapes. This is essential for Henrique, who is not a data engineer but needs to understand the implications.

### 2.3 Ethical and Clear Representation
&emsp;Because these visuals can influence real decisions about clients and risk, we explicitly considered ethical aspects:

* Avoiding misleading scales: charts use consistent baselines and proportions so that differences between fields or clients are not exaggerated.

* Highlighting data limitations: the Executive Dashboard lists missing fields (e.g., documents without issue date or expiry date). This reminds users that decisions should consider data quality constraints.

* Separation of quality vs. business risk: the dashboards focus on data signals (completeness, processing status, document coverage), not on automatically labeling clients as “good” or “bad”. This prevents over-interpretation of limited data and respects the analyst’s role in final judgment.

&emsp;We maintain visual consistency through La Source's distinctive branding: a professional blue and yellow color palette, inspired by SKZ Oberle itself. The visual language is intentionally clean and professional, with the La Source logo prominently displayed in the sidebar navigation. Accent colors are reserved for emphasis (highlighting missing fields or critical warnings) rather than decoration, reinforcing honest and readable communication.

### 2.4 How the Infographic Supports Decision-Making

&emsp;For our business scenario, the infographics support two types of decisions:

* Operational decisions by Elisa
    * Where should she focus her reconciliation effort today? (via Executive Report quality indicators)
    * Which client is missing key documents? (via Client Analysis deep-dive)
    * Which fields are systematically incomplete and may require process changes with the client? (via Data Explorer comprehensive view)
* Strategic decisions by Henrique
    * Is the data foundation mature enough to rely on aggregated KPIs? (answered by Executive Report quality score and completeness metrics)
    * Which clients or document types represent higher operational risk? (identified through Client Analysis and Data Explorer patterns)
    * How is the system evolving over time? (monitored via Executive Report trend indicators)

&emsp;By presenting quality and coverage visually, the app helps them move from intuition and manual checks to evidence-based prioritization.

## Persona Alignment
### 3.1 Elisa Ferraz – Senior Financial Analyst
Elisa's main pain is spending "dozens of hours a week just gathering and reconciling data," feeling more like a data collector than an analyst. The infographics in the La Source platform are explicitly designed to shift her role back to analysis.

* The Home page immediately validates her role as an analyst and guides her to the appropriate tools, eliminating the confusion of "where do I start?"

* On the Executive Report, she can immediately verify whether today's processing ran correctly and which fields are problematic. This prevents her from discovering data issues only at the end of the month.

* On the Client Analysis page, she no longer needs to manually open multiple PDFs and spreadsheets. All documents for one client are summarized in charts and a single document table, with the option to inspect the raw extracted JSON when she needs to validate a specific field.

* In the Data Explorer, she can quickly identify which clients appear most frequently in the dataset and export curated tables to Excel for deeper investigation, without rebuilding selections from scratch.

&emsp;The overall result is that Elisa spends less time hunting for data and more time interpreting the information the infographics provide.

### 3.2 Henrique Morais – Director of Operations
&emsp;Henrique is responsible for strategic decisions and managing the analyst team. His frustration is the slowness and inconsistency of information, which makes it hard to assess profitability, risk, and client churn. The infographics are his "control tower" for the data platform.

* The Home page establishes his confidence in the platform by presenting it as a strategic advantage tool, with clear messaging about real-time intelligence and dynamic decision-making capabilities.

* The Executive Report answers his first question: "Can I trust the reports that come from this system?" The quality score, completeness bars and issue list give him a quick health check of the underlying data used for profitability or risk dashboards.

* The Data Explorer gives him confidence that the platform is scaling. Seeing the number of clients, document types and processed records reassures him that data coverage is improving, not shrinking.

* When needed, he can rely on the Client Analysis page to validate a specific client before discussing pricing or contractual changes, knowing that the view aggregates all available documents for that CNPJ.

&emsp;By aligning the visual hierarchy to Henrique's strategic questions, the La Source platform's infographics help him move away from "chasing static reports" and toward monitoring a living, constantly updated data ecosystem.


# Summary

&emsp;In Sprint 4, we treated the La Source Data Platform as an interactive infographic ecosystem. The platform consists of four cohesive pages (Home, Executive Report, Client Analysis, Data Explorer) that combine charts, KPIs, annotations, and detailed tables into coherent narratives that:
* guide users from platform introduction to specific analysis tasks,
* reduce Elisa's manual workload through intuitive data access,
* give Henrique confidence in the reliability of the data foundation,
* maintain focus on transparent, ethical communication of data quality and coverage.

&emsp;This documentation explains the reasoning behind those visual choices and shows how the infographics are tightly connected to the needs and frustrations of our personas at SKZ Oberle, while establishing La Source as a trusted platform for data-driven decision making.
