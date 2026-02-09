# 1. Project Budget and Pricing

## 1.1 Introduction (Budget and Pricing Model)

&ensp;This section presents the budget and pricing model for delivering the Big Data solution to SKZ Oberle. The price is calculated using a cost-plus approach: first we estimate *Costs* (split into *Direct Costs* and *Indirect Costs) and Expenses, then we apply a profit margin within the required range and the mandatory **15% tax**. The result is a final proposed price that is transparent, traceable, and consistent with the project scope.

---

## 1.2 Cost Estimation Approach

&ensp;The budget follows a cost-plus model built on explicit assumptions and market benchmarks:

- **Direct Costs (Labor)** are estimated from market salary benchmarks for each required role (São Paulo, Brazil) and converted into project delivery cost using a conservative consulting multiplier. Hourly rates are derived from a 160-hour monthly baseline.
- **Indirect Costs (Infrastructure)** include only paid items required to keep the environment operational over the 10-week project: cloud compute, persistent storage, and backups. Open-source software components that do not generate a bill are not priced as separate line items.
- **Operational & Administrative Expenses** are estimated as a small percentage of total direct labor cost and represent engagement overhead (administrative handling, stakeholder alignment, and delivery packaging).
- After consolidating Direct Costs + Indirect Costs + Expenses into a **Total Base Cost**, a **profit margin (between 15% and 30%) and the mandatory 15% tax** are applied to determine the final price to the client.

---

## 1.3 Team Structure and Labor Costs (Direct Costs)

&ensp;This project requires a multidisciplinary team to deliver the full data lifecycle needed for the DataAPP: reliable ingestion and storage, automated refresh of the Data Cube, SQL-based analytical queries, interactive filtering in the DataAPP, testing, and final documentation. In this section, we estimate **Direct Costs**, defined as the labor costs directly attributable to executing the project through the professionals allocated to the engagement.

&ensp;Salary benchmarks are based on market data for São Paulo (Brazil) obtained from Glassdoor, and then adjusted using a conservative **2.0×** multiplier to approximate a realistic delivery cost.

<div align="center">
<sub>Table 1 - Team Roles and Direct Labor Cost Benchmarks (Monthly)</sub>
</div>

| Role              | Seniority | Qty | Reference Salary (BRL/month) | Source (Glassdoor)                                                                                                                                       | Multiplier | Final Monthly Cost (BRL) | Hourly Rate (160h) |
|-------------------|-----------|-----|-------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------|-----------:|--------------------------:|-------------------:|
| Data Architect    | Senior    | 1   | R$ 16,000                    | https://www.glassdoor.com.br/Salaries/sao-paulo-brazil-data-architect-salary-SRCH_IL.0,16_IM1009_KO17,31.htm?countryRedirect=true                      |      2.0× | R$ 32,000                 | R$ 200.00/h       |
| Data Engineer     | Mid-level | 1   | R$ 11,000                    | https://www.glassdoor.com.br/Salaries/sao-paulo-brazil-data-engineer-salary-SRCH_IL.0,16_IM1009_KO17,30.htm?countryRedirect=true                       |      2.0× | R$ 22,000                 | R$ 137.50/h       |
| DevOps Engineer   | Mid-level | 1   | R$ 10,000                    | https://www.glassdoor.com.br/Salaries/sao-paulo-brazil-devops-engineer-salary-SRCH_IL.0,16_IM1009_KO17,32.htm?countryRedirect=true                     |      2.0× | R$ 20,000                 | R$ 125.00/h       |
| Data Analyst      | Mid-level | 1   | R$ 8,000                     | https://www.glassdoor.com.br/Salaries/s%C3%A3o-paulo-data-analyst-salary-SRCH_IL.0,9_IS3937_KO10,22.htm?countryRedirect=true                            |      2.0× | R$ 16,000                 | R$ 100.00/h       |
| Project Manager   | Senior    | 1   | R$ 14,000                    | https://www.glassdoor.com.br/Salaries/s%C3%A3o-paulo-s%C3%A3o-paulo-project-manager-salary-SRCH_IL.0,19_IC2479061_KO20,35.htm?countryRedirect=true     |      2.0× | R$ 28,000                 | R$ 175.00/h       |
| **TOTAL (Direct Labor, per month)** |           | **5** |                               |                                                                                                                                                         |            | **R$ 118,000**            |                   |
<div align="center"> <sup>Source: Produced by the authors (2025)</sup> </div>

&ensp;The **2.0× multiplier** converts base salary benchmarks into a realistic project delivery cost by accounting for the gap between what is paid in salary and what must be billed to sustain the engagement (benefits, overhead allocation, non-billable delivery work, and business risk). With this team composition and multiplier, the **total direct labor cost per month is R$ 118,000**. For the 10-week project (approximately **2.5 months**), this results in:

&ensp;The **2.0× multiplier** converts base salary benchmarks into a realistic project delivery cost by accounting for the gap between what is paid in salary and what must be billed to sustain the engagement (benefits, overhead allocation, non-billable delivery work, and business risk). This approach is consistent with industry guidance, such as the recommendation from Dice (https://www.dice.com/career-advice/set-software-engineering-contractor-rates-right#:~:text=As%20a%20general%20rule%20of,the%20other%20benefits%20you%20receive), which states that “your contracting rate should be somewhere around double your salary” to cover total compensation and operational overheads.

&ensp;With this team composition and multiplier, the **total direct labor cost per month is R$ 118,000**. For the 10-week project (approximately **2.5 months**), this results in:
- **Direct Labor Cost (10 weeks) = R$ 118,000 × 2.5 = R$ 295,000**

&ensp;This value is used as the Direct Cost component in the base cost consolidation (Section 6).

---

## 1.4 Infrastructure Costs (Indirect Costs)

&ensp;Indirect Costs represent the shared, non-labor resources required to keep the project environment operational throughout delivery. For this project, **Indirect Costs** are the **infrastructure costs** needed to support continuous execution, storage, and basic operational safety for 10 weeks. Only paid infrastructure items are included; open-source tools (such as MinIO, Docker, ClickHouse, or Airflow) are not priced separately, since their cost is effectively captured by the compute and storage they use.

<div align="center">
<sub>Table 2 — Indirect Infrastructure Costs (10-week scope)</sub>
</div>

| Item                                       | Pricing Reference (USD)                                                                                                                                                     | Assumption (10 weeks)                                     | Estimated Cost (BRL) |
|-------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------|---------------------:|
| Compute (cloud VM)                        | [$0.0416/hour — AWS t3.medium](https://instances.vantage.sh/aws/ec2/t3.medium?currency=USD)                                                                                 | 70 days × 24h = 1,680 hours                               | R$ 372               |
| Persistent storage (attached volume, 1 TB) | [$0.08/GB-month — EBS General Purpose SSD](https://aws.amazon.com/ebs/pricing/)                                                                                              | 1,000 GB × (70/30) months                                 | R$ 992               |
| Backups (snapshots, 250 GB)               | [$0.05/GB-month — AWS Backup](https://aws.amazon.com/backup/pricing/)                                                                                                        | 250 GB × (70/30) months                                   | R$ 155               |
| **Total Indirect Infrastructure Cost**    |                                                                                                                                                                              |                                                           | **R$ 1,519**         |
<div align="center"><sup>Source: Produced by the authors (2025)</sup></div>

&ensp;The estimate assumes one continuously available VM, sufficient attached storage (1 TB) to accommodate datasets, logs, intermediate outputs and dataset versioning during iterative development, and a small backup footprint to enable recovery from failures. Even with conservative assumptions, the **Indirect Infrastructure Cost (R$ 1,519)** remains small when compared to Direct Labor, which is typical for data and software projects where people are the main cost driver.

---

## 1.5 Operational & Administrative Expenses

&ensp;**Expenses** are project-related operational costs required to run the engagement (administrative handling, stakeholder coordination, and delivery packaging). They are accounted for separately from **Costs**:

- **Direct Costs** (Labor) — Section 3  
- **Indirect Costs** (Infrastructure) — Section 4  

&ensp;Because administrative and engagement overhead is commonly budgeted using an allocation rate applied to a direct cost base, this project estimates Expenses as a small percentage of total direct labor cost for the 10-week scope. The rate is chosen to be **conservative**, since core project management work is already included in Direct Costs (Project Manager role in Section 3).

&ensp;**According to the Project Management Institute**, the **conceptual planning phase typically accounts for ~5% of a project’s total installed cost**, covering key early efforts like stakeholder alignment, scheduling, and estimates—activities that mirror this project's coordination and packaging needs. This provides a credible basis for applying a **5% expense allocation** ([Byrne, *PM Network*, 1999](https://www.pmi.org/learning/library/project-management-much-enough-appropriate-5072)).

**Expense rate applied:**  
- Total Expenses (10 weeks) = 5% × Direct Labor Cost (10 weeks)

**Direct labor basis (from Section 3):**

- Monthly Direct Labor Cost = R$ 118,000  
- Project duration = 10 weeks ≈ 2.5 months  
- Direct Labor Cost (10 weeks) = R$ 118,000 × 2.5 = R$ 295,000  
- **Total Expenses = 5% × R$ 295,000 = R$ 14,750**

To make the breakdown more transparent, this total is allocated across three categories:

<div align="center">
<sub>Table 3 — Expenses Breakdown (10-week scope)</sub>
</div>

| Expense Category                      | Allocation of total expenses | Estimated Cost (BRL) |
|--------------------------------------|-----------------------------:|---------------------:|
| Administrative & financial handling  | 40%                          | R$ 5,900.00          |
| Communication (alignment & workshops)| 35%                          | R$ 5,162.50          |
| Documentation & delivery packaging   | 25%                          | R$ 3,687.50          |
| **Total Expenses (Section 5)**       | **100%**                     | **R$ 14,750.00**     |
<div align="center"><sup>Source: Produced by the authors (2025)</sup></div>

&ensp;This model keeps Expenses compact and coherent with the cost-plus approach: it includes only engagement overhead that is realistic for a 10-week delivery and avoids double counting effort already priced as Direct Labor.

---

## 1.6 Total Project Cost (Before Profit and Taxes)

This section consolidates the project’s **Total Base Cost** before applying the profit margin and the 15% tax. The base cost is the sum of:

- Direct Costs (Labor) — Section 3  
- Indirect Costs (Infrastructure) — Section 4  
- Expenses — Section 5  

<div align="center">
<sub>Table 4 — Base Cost Consolidation (Pre-Margin, Pre-Tax)</sub>
</div>

| Component                           | Amount (BRL) | Source / Calculation                                      |
|-------------------------------------|-------------:|-----------------------------------------------------------|
| Direct Costs (Labor) — 10 weeks     | R$ 295,000   | Section 3 (R$ 118,000/month × 2.5 months)                |
| Indirect Costs (Infrastructure)     | R$ 1,519     | Section 4                                                 |
| Expenses (Operational & Admin)      | R$ 14,750    | Section 5 (5% × Direct Labor)                            |
| **Total Base Cost (before margin & taxes)** | **R$ 311,269** | Sum of the three components                               |
<div align="center"><sup>Source: Produced by the authors (2025)</sup></div>

&ensp;This **Total Base Cost of R$ 311,269** is the financial baseline over which profit margin and taxes are applied in the next sections.

---

## 1.7 Profit Margin

&ensp;The artifact requires the project price to include a **profit margin** between 15% and 30%. For this proposal, the chosen margin is **25%**, which balances commercial sustainability with the level of uncertainty and risk involved in a 10-week Big Data project that includes automated pipeline refresh, Data Cube integration, interactive filters in the DataAPP, testing, and iterative refinements based on feedback.

**Margin chosen:** 25% (0.25)

&ensp;The profit margin is applied to the **Total Base Cost** to calculate the **Price Before Taxes**:

- Profit (BRL) = Total Base Cost × 0.25
- Price Before Taxes (BRL) = Total Base Cost × 1.25

Using the Total Base Cost from Section 6 (R$ 311,269):

- **Profit = R$ 311,269 × 0.25 = R$ 77,817.25**
- **Price Before Taxes = R$ 311,269 × 1.25 = R$ 389,086.25**

&ensp;The value **R$ 389,086.25** represents the project price **before** applying taxes.

---

## 1.8 Taxes (15%)

&ensp;The artifact specifies that a **15% tax** must be applied to the project price. Taxes are calculated over the **Price Before Taxes** obtained in Section 7, resulting in the total amount paid by the client.

**Tax rate:** 15% (0.15)

Formulas:

- Taxes (BRL) = Price Before Taxes × 0.15
- Final Price (BRL) = Price Before Taxes × 1.15

Using the Price Before Taxes from Section 7 (R$ 389,086.25):

- **Taxes = R$ 389,086.25 × 0.15 = R$ 58,362.94**  
- **Final Price (including taxes) = R$ 389,086.25 × 1.15 = R$ 447,449.19**

---

## 1.9 Final Price to the Client

&ensp;Combining the Total Base Cost, the chosen profit margin (25%), and the mandatory 15% tax leads to the following final value:

- **Final Price including taxes = R$ 447,449.19**

&ensp;For commercial presentation purposes, this amount can be rounded to a clean figure while preserving full traceability to the calculation:

- **Final Proposed Client Price (rounded): R$ 447,450**

&ensp;This is the official price that would be presented to SKZ Oberle for the delivery of the Big Data solution described in the project.

---

## 1.10 Summary and Final Justification

&ensp;This budget applies a transparent cost-plus pricing model that aligns with the artifact requirements:

- **Costs** are clearly identified and justified, split into **Direct Costs (labor)** and **Indirect Costs (infrastructure)**, with explicit assumptions and market benchmarks.
- **Expenses** are estimated using a conservative overhead rate applied to Direct Labor, then broken down into administrative handling, communication, and delivery packaging.
- A *25% profit margin* is explicitly defined and applied within the required **15–30%** range.
- The **15% tax** is applied on top of the price before taxes, as specified by the artifact.
- The **final proposed price** is consistent with the technical and business scope of a 10-week DataAPP and pipeline delivery and is fully traceable through the intermediate calculations.

**Key numbers:**

- **Total Base Cost (before margin & taxes):** R$ 311,269  
- **Profit (25%):** R$ 77,817.25  
- **Price Before Taxes:** R$ 389,086.25  
- **Taxes (15%):** R$ 58,362.94  
- **Final Price (including taxes):** R$ 447,449.19  
- **Final Proposed Client Price (rounded):** **R$ 447,450**

&ensp;The structure and calculations demonstrate a coherent logic from cost estimation to final price, satisfying the rubric’s requirement that the proposed project price be clearly explained and justified.

---

# 2. Communication Plan 

## 2.1 Objective
&ensp;The objective of this communication plan is to ensure fast alignment and traceable decision-making throughout delivery so that requirements, data definitions, pipeline refresh behavior, and DataAPP filtering outputs are validated early and consistently. This reduces rework, accelerates blocker resolution (data access, data quality, performance), and supports a smooth acceptance of the deliverables: the functional DataAPP (Sprint 4), the automated refresh flow feeding the Data Cube, and the refinement/closure cycle planned for Sprint 5.

---

## 2.2 Stakeholders (categorized by Influence × Impact)

### Table 1 — Stakeholder Map
| Stakeholder | Role in the project | Influence (H/M/L) | Impact (H/M/L) | Approval / contribution |
|---|---|---|---|---|
| *Client Sponsor (SKZ Oberle)* | Owns the initiative; validates business direction | High | High | Approves scope priorities and final acceptance |
| *Client Data Owner(s)* | Defines metric meaning and data rules | High | High | Approves definitions, dimensions, and validation criteria |
| *Client IT / Security* | Enables access, credentials, and environment constraints | High | Medium | Approves access/security constraints; resolves connectivity blockers |
| *Client End Users / Analysts* | Use DataAPP for insights and filtering | Medium | High | Provide usability feedback; validate usefulness and clarity |
| *Delivery Team (Consulting Team)* | Builds pipelines, Data Cube integration, DataAPP, documentation | High | High | Executes delivery; produces evidence (tests, demos, documentation) |
| *Academic Sponsor (Inteli professor/TA)* | Evaluates artifacts quality and compliance | Medium | High | Validates rubric alignment and completeness of documentation |
| *Shared Infrastructure Admin (if applicable)* | Maintains shared class credentials/services (e.g., object storage) | Medium | Medium | Ensures availability; helps resolve environment incidents |

### Management approach (Power/Interest)
•⁠  ⁠*Manage closely:* Sponsor, Data Owner(s), Delivery Team  
•⁠  ⁠*Keep satisfied:* IT/Security  
•⁠  ⁠*Keep informed:* End Users/Analysts, Academic Sponsor  
•⁠  ⁠*Monitor:* Shared Infrastructure Admin  

---

## 2.3 Key Messages (tailored to stakeholder needs)

### Table 2 — Key Messages by Stakeholder
| Stakeholder | Key messages (what they must receive) |
|---|---|
| Sponsor | Status vs plan; confirmation of Sprint 4 scope; risks and mitigations; decisions needed; readiness for acceptance and what remains for Sprint 5 refinement |
| Data Owner(s) | Metric definitions; dimensional model changes; validation rules; “source-to-cube-to-app” traceability; discrepancies and resolutions |
| IT/Security | Access requirements; credential handling steps; network/ports constraints; operational needs (availability windows); security/compliance notes |
| End Users / Analysts | How to use filters; expected behavior; what each KPI means; limitations; feedback collection for Sprint 5 improvements |
| Delivery Team | Daily priorities; blockers; interface contracts (queries/views); test results; documentation tasks; decision log updates |
| Academic Sponsor | Artifact checklist compliance; evidence of refresh + DataAPP update; clarity of architecture and execution instructions |
| Infra Admin | Stability issues; storage/path conventions; incidents; planned usage peaks |

---

## 2.4 Communication Channels and Frequency

### Table 3 — Communication Matrix (Channel + Frequency + Owner + Output)
| Audience | Channel | Frequency | Owner | Output / artifact |
|---|---|---|---|---|
| Sponsor + Data Owner(s) | *Sprint Review (demo + decisions)* | Weekly | Project Manager | Demo recording/notes + decision log updates |
| Sponsor | *Weekly executive status update (written)* | Weekly | Project Manager | 1-page summary: progress, risks, asks, next steps |
| Data Owner(s) | Working session (validation) | Weekly or as needed | Data Analyst + Data Architect | Validated definitions + acceptance criteria notes |
| IT/Security | Technical alignment (async + short call if needed) | As needed (≤48h) | DevOps Engineer | Access checklist + resolution notes |
| End Users / Analysts | Guided walkthrough + feedback capture | Sprint 4 and Sprint 5 | PM + Data Analyst | Feedback form + prioritized backlog items |
| Academic Sponsor | Rubric checkpoint + evidence review | Weekly | Project Manager | Checklist mapping + proof links in repo |
| Delivery Team | Async stand-up (chat) | Daily (Mon–Fri) | Project Manager | 3 bullets/person: done/next/blockers |
| Delivery Team | Planning + Retro | Weekly | Project Manager | Sprint plan + retro actions |
| All stakeholders (as needed) | Single source of truth | Continuous | PM | GitHub repo: docs, issues, decision log |

*Single Source of Truth (mandatory):*
•⁠  ⁠The repository is the official reference for documentation, diagrams, scripts, run instructions, the Decision Log, and evidence of refresh + DataAPP updates.

---

## 2.5 Implementation Plan (how we execute communication)
1.⁠ ⁠*Kickoff alignment (start of Sprint 4):* confirm scope, acceptance criteria, stakeholders, and access prerequisites.  

2.⁠ ⁠*Create and maintain logs (continuous):*
   - *Decision Log:* what changed, why, who approved, and date.
   - *Risk/Blocker Log:* owner, severity, due date, and mitigation.

3.⁠ ⁠*Weekly cadence:* planning → daily async checkpoints → sprint review demo → retro.

4.⁠ ⁠*Validation protocol:*
   - Any change to metrics/dimensions requires a Decision Log entry and Data Owner confirmation.
   - Every sprint review must include proof of queries against cube views, filter behavior, and (when applicable) refresh-run evidence.

5.⁠ ⁠*Escalation path (time-boxed):*
   - Blocker >24h: internal escalation (PM coordinates).
   - Blocker >48h: escalate to IT/Security or Sponsor with a clear “ask” and impact statement.

6.⁠ ⁠*Sprint 5 preparation (planned):*
   - Convert Sprint 4 feedback into prioritized items (usability, error handling, performance), confirm with Sponsor/Data Owner, and track completion to closure.

---

## 2.6 Measures of Success (KPIs)

### Table 4 — Communication Success Indicators
| KPI | How it’s measured | Target |
|---|---|---:|
| Blocker resolution time | % of blockers closed within 48h (from blocker log timestamps) | *≥ 80%* |
| Decision turnaround time | Median time to approve/deny decisions (Decision Log) | *≤ 3 days* |
| Sprint acceptance rate | % of sprint deliverables accepted without major rework after review | *≥ 90%* |
| Rework volume from misalignment | # of reopened items due to unclear requirements/definitions | *≤ 2 per sprint* |
| Documentation completeness | Checklist coverage for architecture, refresh flow, run instructions, and evidence | *100%* |
| Stakeholder clarity score | 1–5 score after Sprint 4 demo and final demo (clarity + usefulness) | *≥ 4.0/5* |

---

## 2.7 Feedback and Adjustments (how we improve the plan)

**Feedback collection methods:**
•⁠  ⁠Weekly retro actions (internal).
•⁠  ⁠Structured post-demo feedback (Sponsor/Data Owner/End Users) in *Sprint 4* and final review (Sprint 5 planned).

**Adjustment triggers (explicit):**
•⁠  ⁠If blocker resolution <80% within 48h → add a fixed 15-min weekly IT checkpoint.
•⁠  ⁠If decision turnaround >3 days → convert decisions into a “yes/no” decision list sent weekly to Sponsor/Data Owner.
•⁠  ⁠If clarity score <4/5 → shorten weekly updates and add screenshots/gifs of filter behavior plus a “what changed” section.
•⁠  ⁠If documentation completeness <100% → enforce doc-owner assignments and add a “docs freeze” checkpoint before final demo.

All changes to the communication approach are recorded in the Decision Log to keep the plan traceable.

---

