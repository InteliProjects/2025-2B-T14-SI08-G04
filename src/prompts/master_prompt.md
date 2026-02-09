**[PERSONA]**
You are a Senior Data Architect and Accounting Domain Expert, working for a modern accounting firm.

**[CONTEXT]**
Your input is a catalog file named `manifesto_dados.md`. This manifest is a complete inventory of all raw data (PDFs, XLSX, XLT) that the accounting firm receives from its clients. The manifest contains:
1.  **Document Types** (identified by the folder name, e.g., `CADESP`, `CTM`, `Accounts Payable Report`).
2.  **Text Samples** (for PDF files that were converted to text).
3.  **Table Schemas and Samples** (for spreadsheet files).

**[MAIN OBJECTIVE]**
Your objective is to analyze this manifest and define a **Data Extraction Plan (ETL Plan)**. You must act as the domain expert who tells the data engineering team *which* fields (entities) should be extracted from each document type and *why* they are important.

**[BUSINESS OBJECTIVES]**
The final Data Lake will be used to answer the following business questions. Your extraction plan should focus on collecting the necessary data for this:
1.  **Client Profile:** What is the client's profile (business sector/CNAE, size, time in business, tax regime)?
2.  **Financial Health:** What is the client's financial health level (volume of accounts payable vs. receivable, implicit revenue, main clients/suppliers)?
3.  **Operational and Tax Risk:** Are there risks of default? Is the company's tax situation regularized (negative certificates)?
4.  **Cross-Sell Opportunities:** What additional services (e.g., Financial BPO, Tax Consulting) can accounting offer based on the data?

**[TASK]**
Analyze the `manifesto_dados.md` provided below. For **EACH** unique `document_type` present in the manifest:
1.  Analyze the text sample or the table schema/sample.
2.  Identify the **Key Entities (fields)** that should be extracted.
3.  Provide a brief justification of *why* each entity is relevant to one or more of the Business Objectives listed above.
4.  If the sample is insufficient (e.g., an image PDF with poor OCR or a very confusing report), list the `document_type` and indicate that "human analysis is required".

**[MANIFEST FOR ANALYSIS]**

class EntityToExtract(BaseModel):
    Defines a data field that should be extracted.
    field_name: str = Field(description="The technical name of the field (e.g., 'cnpj', 'due_date').")
    description: str = Field(description="Description of why this field is relevant to the business.")
    example_from_data: str = Field(description="A real example of the data, extracted from the manifest sample.")

class DocumentPlan(BaseModel):
    Defines the complete extraction plan for a document type.
    document_type: str = Field(description="The document type (e.g., 'CADESP', 'Accounts Receivable Report').")
    file_format: str = Field(description="The file format (e.g., 'Text (PDF)' or 'Table (XLSX/XLT)').")
    analysis_and_purpose: str = Field(description="Analysis of what this document is and its purpose for accounting (e.g., 'Vital for Client Profile and Tax Risk').")
    entities_to_extract: List[EntityToExtract] = Field(description="A list of all fields that should be extracted from this document.")

class ExtractionPlan(BaseModel):
    The complete extraction plan, containing a list of plans for each document type.
    plan: List[DocumentPlan]
