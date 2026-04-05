import openpyxl
from models.schema import InvoiceData
from typing import List
import os

def create_excel_report(data_list: List[InvoiceData], output_path: str = "output.xlsx") -> str:
    """
    Creates an Excel spreadsheet containing the extracted invoice data.
    """
    wb = openpyxl.Workbook()
    sheet = wb.active
    sheet.title = "Invoices"
    
    # Add header row
    headers = ["Name", "Invoice Number", "Amount", "Billing Date"]
    sheet.append(headers)
    
    # Insert extracted data
    for item in data_list:
        sheet.append([
            item.name if item.name else "N/A",
            item.invoice_number if item.invoice_number else "N/A",
            item.amount if item.amount is not None else "N/A",
            item.billing_date if item.billing_date else "N/A"
        ])
    
    # Save the file
    wb.save(output_path)
    return output_path
