# invoice_qc/validator.py
from typing import List, Dict, Any, Tuple
from decimal import Decimal
from datetime import date
from .models import ExtractedInvoice, ValidationResult, ValidationSummary, FINANCE_PRECISION

def validate_invoice(invoice: ExtractedInvoice, batch_data: List[ExtractedInvoice]) -> ValidationResult:
    """Applies all rules to a single ExtractedInvoice."""
    errors = []
    
    # C001: Missing Core ID
    if not (invoice.invoice_number and invoice.invoice_date and invoice.seller_name and invoice.buyer_name):
        errors.append("C001_missing_core_fields")
        
    # C004: Negative Totals
    if (invoice.net_total is not None and invoice.net_total < 0) or \
       (invoice.tax_amount is not None and invoice.tax_amount < 0) or \
       (invoice.gross_total is not None and invoice.gross_total < 0):
        errors.append("C004_negative_totals")

    # B001: Total Sum Check (Net + Tax = Gross)
    TOLERANCE = FINANCE_PRECISION 
    if invoice.net_total is not None and invoice.tax_amount is not None and invoice.gross_total is not None:
        calculated_gross = (invoice.net_total + invoice.tax_amount).quantize(TOLERANCE)
        if abs(calculated_gross - invoice.gross_total) > TOLERANCE:
            errors.append("B001_totals_mismatch")
            
    # B003: Due Date Logic (Due >= Invoice Date)
    if isinstance(invoice.invoice_date, date) and isinstance(invoice.due_date, date):
        if invoice.due_date < invoice.invoice_date:
            errors.append("B003_due_date_before_invoice_date")

    # A001: Potential Duplicate (checks against other items in the batch)
    duplicate_count = sum(
        1 for other in batch_data
        if other.invoice_id != invoice.invoice_id and
           other.invoice_number == invoice.invoice_number and
           other.seller_name == invoice.seller_name and
           other.invoice_date == invoice.invoice_date
    )
    if duplicate_count > 0:
        errors.append("A001_potential_duplicate")

    # Convert ValidationResult model to a standard dict for consistency in the pipeline
    return ValidationResult(
        invoice_id=invoice.invoice_id,
        is_valid=(len(errors) == 0),
        errors=errors
    )

def run_validation(invoice_data: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], ValidationSummary]:
    """Runs validation on a list of invoice dictionaries."""
    
    invoices = []
    for i, data in enumerate(invoice_data):
        try:
            invoices.append(ExtractedInvoice(**data))
        except Exception as e:
            invoice_id = data.get('invoice_id', f'unknown_index_{i}')
            print(f"Failed to parse invoice {invoice_id} into model: {e}")
            invoices.append(ExtractedInvoice(invoice_id=invoice_id)) 

    # Run Per-Invoice Validation
    results = [validate_invoice(inv, invoices) for inv in invoices]
    
    # Compute Summary
    total_invoices = len(results)
    valid_invoices = sum(1 for r in results if r.is_valid)
    invalid_invoices = total_invoices - valid_invoices
    
    error_counts: Dict[str, int] = {}
    for r in results:
        for error in r.errors:
            error_counts[error] = error_counts.get(error, 0) + 1
            
    summary = ValidationSummary(
        total_invoices=total_invoices,
        valid_invoices=valid_invoices,
        invalid_invoices=invalid_invoices,
        error_counts=error_counts
    )
    
    # Convert ValidationResult models to dictionaries for JSON output
    dict_results = [r.model_dump() for r in results]
    
    return dict_results, summary