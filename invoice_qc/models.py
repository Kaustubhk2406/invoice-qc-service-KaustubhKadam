# invoice_qc/models.py
# invoice_qc/models.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import date
from decimal import Decimal

# Helper constant for financial precision
FINANCE_PRECISION = Decimal('0.01')

class LineItem(BaseModel):
    description: Optional[str] = None
    quantity: Optional[Decimal] = None
    unit_price: Optional[Decimal] = None
    line_total: Optional[Decimal] = None

class ExtractedInvoice(BaseModel):
    # Core Metadata
    invoice_id: str
    invoice_number: Optional[str] = None
    
    # Dates (Pydantic will attempt to parse from string/date object)
    invoice_date: Optional[date] = None 
    due_date: Optional[date] = None
    
    # Parties
    seller_name: Optional[str] = None
    seller_vat_id: Optional[str] = None
    buyer_name: Optional[str] = None
    buyer_vat_id: Optional[str] = None
    
    # Money
    currency: Optional[str] = None
    net_total: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    gross_total: Optional[Decimal] = None
    payment_terms: Optional[str] = None
    
    # Items
    line_items: List[LineItem] = Field(default_factory=list)
    
class ValidationResult(BaseModel):
    invoice_id: str
    is_valid: bool
    errors: List[str]
    
class ValidationSummary(BaseModel):
    total_invoices: int
    valid_invoices: int
    invalid_invoices: int
    error_counts: Dict[str, int]