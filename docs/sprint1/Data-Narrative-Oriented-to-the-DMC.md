# 1. Data Narrative Oriented to the DMC

&emsp;This section aims to build a narrative grounded in the Data Model Canvas (DMC). The purpose is to make the data model understandable and actionable by translating the project's technical structures into a clear, human-centered story. This story reveals the value that data will bring to decision-making within SKZ Oberle, connecting day-to-day business problems with the proposed data engineering solution.

&emsp;What will be developed below is the foundation of this narrative, composed of two pillars: the Data Consumer Personas (who the data consumers are) and the Data Storytelling (how their work-lives will change).

## 1.1 Data Consumer Persona

&emsp;A persona is a design tool that represents a user archetype. It is a fictional, yet realistic, character created to reflect the needs, goals, and frustrations of a specific user group [[1]](#ref1).

&emsp;For this project, based on the kick-off responses, two main groups of data consumers with distinct needs were identified: the **operational-tactical user** and the **strategic-managerial user**. These two personas were chosen because they represent these two levels of data consumption at SKZ Oberle:

1. **Elisa Ferraz (The Analyst):** Represents the primary, technical user who directly experiences the pain of data fragmentation and manual reconciliation in her daily work.  
2. **Henrique Morais (The Director):** Represents the secondary, strategic user who suffers the *consequence* of that fragmentation: the lack of reliable, near real-time reports needed to make high-level business decisions.

&emsp;Below are the detailed profiles for each persona.

<div align="center">
<sub>Figure 1 - Persona Elisa</sub>
<img src="../../assets/persona_elisa.png" width="100%" alt="Persona Elisa Ferraz">
<sup>Source: Material produced by the authors (2025).</sup>
</div>
<br>

&emsp;Elisa is the Senior Financial Analyst. Her main frustration is that, despite being highly skilled for analysis, she spends most of her time on manual, repetitive tasks: collecting, cleaning, and reconciling data from scattered sources (ERPs, spreadsheets). She feels more like a "data collector" than an analyst, which delays deliveries and prevents her from generating proactive insights.

<div align="center">
<sub>Figure 2 - Persona Henrique</sub>
<img src="../../assets/persona_henrique.png" width="100%" alt="Persona Henrique Morais">
<sup>Source: Material produced by the authors (2025).</sup>
</div>
<br>

&emsp;Henrique is the Director of Operations and the key strategic decision-maker. His primary pain is the slowness and inconsistency of the information he receives. He relies on static, outdated reports, which prevents him from making proactive decisions about client profitability, risks (like client churn), or expansion opportunities.

## 1.2 Data Storytelling

&emsp;Data Storytelling is the practice of translating complex data analysis into a compelling narrative. To structure this narrative, the **User Journey Map** framework was utilized [[2]](#ref2).

&emsp;The User Journey Map was selected as the best framework for this artifact because it allows for a clear, direct visual contrast between the **problem** (the "Before" journey, filled with pain points) and the **solution** (the "After" journey, filled with opportunities). It directly connects the personas' real-world limitations to the value points the Data Lake project will create, aligning perfectly with the evaluation criteria.

&emsp;The story is organized into two sets of journeys ("Before" vs. "After"), one for each persona, illustrating the transformation enabled by the project.

**The "Before" Journey (The Current Problem)**

&emsp;These journeys map the current state, illustrating the daily frustrations caused by the fragmented data infrastructure. They show the manual processes, pain points, and lost opportunities that justify the project's existence.

<div align="center">
<sub>Figure 3 - Before Journey Elisa</sub>
<img src="../../assets/elisa_sad_journey.png" width="100%" alt="Before Journey Map - Elisa">
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp;Elisa's "sad" journey details her daily "treasure hunt" for data. She spends hours on manual reconciliation, dealing with errors and rework, and ends the cycle frustrated by delivering reports that are already outdated when they are finished.

<div align="center">
<sub>Figure 4 - Before Journey Henrique</sub>
<img src="../../assets/henrique_sad_journey.png" width="100%" alt="Before Journey Map - Henrique">
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp;Henrique's "sad" journey shows his management routine based on partial, delayed data. He compares inconsistent reports, makes decisions "in the dark" (based on intuition), and only identifies opportunities (such as a client at risk) after it is too late.

**The "After" Journey (The Proposed Solution)**

&emsp;These journeys map the future state, showing how the centralized Data Lake and unified data access (which will enable future dashboards) resolve the defined pain points and transform the personas' responsibilities.

<div align="center">
<sub>Figure 5 - After Journey Elisa</sub>
<img src="../../assets/elisa_happy_journey.png" width="100%" alt="After Journey Map - Elisa">
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp;Elisa's "happy" journey begins with her accessing the single, unified data source: the centralized Data Lake, which is the project's main objective. Her focus shifts dramatically. Instead of spending dozens of hours per week on manual reconciliations, she now works with the standardized structure and governed data provided by the new foundation.

&emsp;This frees the team from repetitive tasks, allowing her to spend time generating insights, such as analyzing client profitability or tax compliance risks. She can collaborate more effectively with managers and, critically, begin to prepare and validate the high-quality datasets necessary for SKZ Oberle's long-term strategic goal: the development of a future "AI financial assistant".

<div align="center">
<sub>Figure 6 - After Journey Henrique</sub>
<img src="../../assets/henrique_happy_journey.png" width="100%" alt="After Journey Map - Henrique">
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp;Henrique's "happy" journey shows him accessing near real-time strategic reports. He interprets consistent KPIs, makes evidence-based decisions, and collaborates with his team using a unified data language. Most importantly, he begins to anticipate risks and opportunities before they happen.

## Conclusion

&emsp;The Personas and User Journeys demonstrate an understanding of the business context and the real-world problems faced by SKZ Oberle. They validate the project's central objective: to create a centralized data foundation (Data Lake) that eliminates manual, repetitive work and enables a cultural transformation.

&emsp;This transformation involves evolving from a reactive operation, based on static reports and past data, to a strategic and proactive operation enabled by governed data and faster analytics. The proposed solution not only resolves the immediate pains of Elisa and Henrique but, most importantly, serves as the critical, non-negotiable foundation for SKZ Oberle's strategic goal.

&emsp;Currently, the lack of unified data makes it difficult to use AI and advanced analytics. This project directly solves that problem. By building this governed Data Lake, this project is the first step that will enable the ideal future state envisioned by the partner: an ecosystem where an AI financial assistant can query unified data to answer complex questions, automate reports, and identify risks proactively.

## References

<a id="ref1"></a> [1] AELA CONTENTS. Como criar personas para projetos de UX Design? [How to create personas for UX Design projects?]. Aela. Published on Mar. 11, 2021. Available at: https://medium.com/aela/como-criar-personas-para-projetos-de-ux-design-917f861e4d70.

<a id="ref2"></a> [2] FIGMA. What is a user journey map?. Figma. Available at: https://www.figma.com/resource-library/user-journey-map/.
