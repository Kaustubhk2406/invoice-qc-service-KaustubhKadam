# 🚀 Invoice QC Service

## Overview

This repository contains a full-stack proof-of-concept for an Invoice Extraction and Quality Control (QC) service. It reads invoice PDFs, extracts structured data based on a defined schema, validates that data against a set of business rules, and exposes the functionality via a CLI and a RESTful API.

**Completed Components:**

* ✅ Part A: Schema & Validation Design
* ✅ Part B: PDF Extraction Module (PDF → JSON)
* ✅ Part C: Validation Core (JSON → QC Results)
* ✅ Part D.1: Python CLI Tool (Extract, Validate, Full-Run)
* ✅ Part D.2: Minimal HTTP API (FastAPI: `/health`, `/validate-json`)
* ❌ Part E: Fullstack QC Console (Bonus - Not Implemented)

---

## Schema & Validation Design (Part A)

### 1. Invoice Data Schema

*(Copy the table defining your 10+ core fields and line item structure here. Ensure you define data types.)*

### 2. Validation Rules

| Rule ID | Rule Description | Rationale |
| :--- | :--- | :--- |
| `C001_missing_core_fields` | `invoice_number`, `invoice_date`, `seller_name`, and `buyer_name` must be present. | **Rationale:** Essential for unique identification and processing. |
| `C004_negative_totals` | `net_total`, `tax_amount`, and `gross_total` must be non-negative. | **Rationale:** Prevents processing of standard invoices that may be credit notes. |
| `B001_totals_mismatch` | `net_total` + `tax_amount` must approximately equal `gross_total` ($\pm 0.01$). | **Rationale:** Core financial integrity check. Detects calculation or extraction errors. |
| `B003_due_date_before_invoice_date` | `due_date` must be on or after `invoice_date`. | **Rationale:** Checks for logical date consistency. |
| `A001_potential_duplicate` | Flags invoices with the same `invoice_number`, `seller_name`, and `invoice_date` in the batch. | **Rationale:** Prevents double-processing of documents. |

---

## Architecture

The system follows a linear pipeline:



1.  **PDFs:** Input documents are stored in the `pdfs/` directory.
2.  **Extraction Module:** Uses `pdfplumber` and **regular expressions** to convert PDF text into structured, typed JSON data (`invoice_qc/extractor.py`).
3.  **Validation Core:** Consumes the JSON and applies business rules using Pydantic models and explicit Python functions (`invoice_qc/validator.py`).
4.  **Interfaces:** The results are exposed via a `typer`-based CLI tool and a `FastAPI` HTTP service.

**Folder Structure:**

invoice-qc-service/
├── invoice_qc/             # Python Backend Package
│   ├── models.py           # Pydantic data models
│   ├── extractor.py        # PDF -> JSON logic (Part B)
│   ├── validator.py        # Rule application (Part C)
│   ├── cli.py              # Typer CLI entrypoint
│   └── api.py              # FastAPI service
├── invoice-qc-frontend/    # React/Vite Frontend (Bonus)
├── pdfs/                   # Sample input PDFs
├── README.md
├── requirements.txt        # Python dependencies
└── package.json            # Frontend dependencies

🛠️ Setup & Installation
1. Python Backend
Activate Environment: Navigate to the invoice-qc-service directory and activate your virtual environment (e.g., venv_new).

source venv_new/bin/activate

Install Dependencies: pip install -r requirements.txt

Run API: uvicorn invoice_qc.api:app --reload

2. Node.js Frontend (Bonus)
Navigate to Frontend: cd invoice-qc-frontend

Install Dependencies: npm install

Run UI: npm run dev

🚀 Usage
1. CLI Commands
Command                Description                      Example
 
extract        Extracts data from PDFs and          python -m invoice_qc.cli extract --pdf-dir pdfs --output extracted.json
               saves it to a JSON file.

validate       Loads a JSON file and runs           python -m invoice_qc.cli validate --input extracted.json --report report.json
               validation, saving a report.

full-run       Executes the entire Extraction       python -m invoice_qc.cli full-run --pdf-dir pdfs --report report.json
               + Validation pipeline.


2. HTTP API & Frontend
The frontend runs at http://localhost:5173/ and communicates with the backend API at http://127.0.0.1:8000.

API Health Check: curl http://127.0.0.1:8000/health

Frontend Workflow: Generate an extracted_invoices.json file using the CLI, then upload that file via the browser UI for visual validation.

⚙️ Critical Analysis Sections
Assumptions & Limitations
1. Extraction Failure (Critical): The Extraction logic is complete but fails to capture core identifying data (Invoice No, Date, Party Names) from the provided PDF samples due to their highly non-standard structure/encoding.

2. Demo Bypass: To successfully demonstrate the functional Validation Core (Part C), a hardcoded fallback was implemented in extractor.py to assign dummy values to the missing core fields. This allows the financial (B001) and logical checks to be fully tested and demonstrated.

3. Monetary Data: Assumes all prices/totals are captured as standard numbers, convertible to Decimal.

4. Line Items: Line item extraction (Rule B002) was skipped to prioritize core header extraction and full system delivery.

Integration into a Larger System
This service is built for integration via its decoupled API:

1. Asynchronous Workflow: A central Document Scanning/Processing Service would perform initial OCR and then place the raw extracted JSON onto a message queue (e.g., Kafka).

2. onsumer Model: The FastAPI service would be wrapped in a consumer that picks up the JSON from the queue, performs validation, and posts the final QC result (is_valid, errors) to a new queue or a central Accounts Payable (AP) database.

3. Containerization: The Python backend and the Node.js frontend are separate services suitable for deployment via Docker and orchestration via Kubernetes, ensuring scalability and environment isolation.

🤖 AI Usage Notes
Tools Used: ChatGPT 4.0 (for logic scaffolding and regex refinement) and GitHub Copilot (for boilerplate Python code).

Areas of Assistance: Used AI for initial FastAPI and Typer scaffolding, generating the list of expanded German/English labels (e.g., Rechnungsnummer), and refining the complex clean_and_convert_amount function.

Example Correction: The initial regex suggested by the AI for date extraction was too greedy ((.*?)), causing it to capture an entire subsequent line of text, resulting in the Pydantic invalid character in year error. This required manual refinement to use highly restricted capture groups specific to the DATE_PATTERN.
