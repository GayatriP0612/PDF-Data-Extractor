import re
from datetime import datetime
from typing import Optional

def normalize_date(date_str: str) -> Optional[str]:
    """
    Attempts to normalize a date string to YYYY-MM-DD format.
    """
    if not date_str:
        return None
        
    date_str = date_str.strip()
    
    # Common formats
    formats = [
        "%Y-%m-%d", "%d-%m-%Y", "%m-%d-%Y",
        "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y",
        "%d %b %Y", "%d %B %Y", "%b %d, %Y", "%B %d, %Y"
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue
            
    # If standard formats fail, try to handle variations or fallback to Gemini's format if it already returned YYYY-MM-DD
    # We might just return the original if it looks like a valid date but unparseable, or rely on gemini to have done it right.
    # A regex to check if it's already YYYY-MM-DD
    if re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
        return date_str
        
    return date_str  # Return original if we couldn't parse it, though we hope it's well-formatted.

def normalize_amount(amount_str: str) -> Optional[float]:
    """
    Cleans up amount string and returns a float.
    Removes currency symbols, commas, etc.
    """
    if not amount_str:
        return None
        
    if isinstance(amount_str, (int, float)):
        return float(amount_str)
        
    # Remove everything except digits, minus sign, and dot
    cleaned = re.sub(r'[^\d.-]', '', amount_str)
    try:
        return float(cleaned)
    except ValueError:
        return None
