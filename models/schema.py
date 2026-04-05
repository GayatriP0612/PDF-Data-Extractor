from pydantic import BaseModel, Field
from typing import Optional

class InvoiceData(BaseModel):
    name: Optional[str] = Field(default=None, description="Customer Name")
    invoice_number: Optional[str] = Field(default=None, description="Invoice Number, Statement Number, or Bill No")
    amount: Optional[float] = Field(default=None, description="Total Amount Payable")
    billing_date: Optional[str] = Field(default=None, description="Billing Date or Invoice Date in YYYY-MM-DD")
