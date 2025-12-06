# invoice_qc/api.py
from fastapi import FastAPI
from typing import List, Dict, Any
from .validator import run_validation
from .models import ValidationSummary, ValidationResult

app = FastAPI(title="Invoice QC Service")

@app.get("/health")
def health_check():
    """Simple health check endpoint."""
    return {"status": "ok", "service": "Invoice QC"}

@app.post("/validate-json", response_model=Dict[str, Any])
def validate_invoices(invoice_data: List[Dict[str, Any]]):
    """
    Accepts a list of invoice JSON objects and runs the full validation process.
    """
    results, summary = run_validation(invoice_data)
    
    return {
        "summary": summary.model_dump(),
        "results": results
    }