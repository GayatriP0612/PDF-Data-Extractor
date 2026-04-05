import re
from typing import Dict, Any, Optional

def try_regex_extraction(text: str) -> Dict[str, Optional[Any]]:
    """
    Attempts to extract fields using common regular expressions.
    """
    data = {
        "name": None,
        "invoice_number": None,
        "amount": None,
        "billing_date": None
    }
    
    # Invoice Number: usually Follows "Invoice No:", "Statement Number", "Bill No"
    inv_match = re.search(r'(?i)(?:invoice\s*no|statement\s*number|bill\s*no|invoice\s*number)[^\w\n]*([\w-]+)', text)
    if inv_match:
        data["invoice_number"] = inv_match.group(1).strip()
        
    # Amount: usually follows "Total Amount", "Amount Due", "Total Payable"
    amt_match = re.search(r'(?i)(?:total\s*amount|amount\s*due|total\s*payable|final\s*amount)[^\d\n]*([\d,]+\.\d{2})', text)
    if amt_match:
        # Note: further normalization should be applied
        data["amount"] = amt_match.group(1).strip()
        
    # Billing Date: usually follows "Billing Date", "Invoice Date", "Statement Date"
    date_match = re.search(r'(?i)(?:billing\s*date|invoice\s*date|statement\s*date|date)[^\w\n]*((?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4})|(?:\d{4}[-/]\d{2}[-/]\d{2})|(?:\w{3,9}\s+\d{1,2},?\s+\d{4}))', text)
    if date_match:
        data["billing_date"] = date_match.group(1).strip()
        
    # Name: This is hardest via regex, often just at the top or after "Name:"
    name_match = re.search(r'(?i)name:\s*([a-z\s]+)', text)
    if name_match:
        # Take first two words
        data["name"] = " ".join(name_match.group(1).strip().split()[:3])
        
    return data

def is_extraction_complete(data: dict) -> bool:
    """
    Checks if all required fields are extracted successfully without None.
    """
    return all(data.get(k) is not None for k in ["name", "invoice_number", "amount", "billing_date"])
