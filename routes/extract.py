import os
import uuid
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import ValidationError

from services.pdf_parser import parse_document
from services.gemini_service import extract_invoice_data_with_llm
from services.excel_exporter import create_excel_report
from utils.regex_extractor import try_regex_extraction, is_extraction_complete
from utils.normalization import normalize_date, normalize_amount
from models.schema import InvoiceData

router = APIRouter()

def clean_temp_file(path: str):
    """
    Cleans up the generated excel file after response.
    """
    if os.path.exists(path):
        try:
            os.remove(path)
        except Exception as e:
            print(f"Error removing temp file {path}: {e}")

@router.post("/extract", response_class=FileResponse)
async def extract_invoice(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...)
):
    """
    Extracts structured data from uploaded invoice files (PDF/Images).
    Uses a hybrid approach: regex first, then Gemini API.
    Returns an Excel file with the extracted data.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
        
    extracted_data_list = []
    
    for file in files:
        # 1. Provide the bytes
        file_bytes = await file.read()
        filename = file.filename
        
        # 2. Extract Text via PDF Parser or OCR
        try:
            text = parse_document(file_bytes, filename)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to parse document {filename}: {str(e)}")
            
        if not text.strip():
            print(f"Warning: No text found in {filename}")
            continue
            
        # 3. Hybrid Strategy: Try Regex first
        raw_data = try_regex_extraction(text)
        
        # If extraction is incomplete, fallback to Gemini API
        if not is_extraction_complete(raw_data):
            print("Regex missing fields, leveraging Gemini API...")
            llm_data = extract_invoice_data_with_llm(text)
            
            # Merge LLM data over regex data where regex was missing
            for k, v in raw_data.items():
                if v is None and llm_data.get(k) is not None:
                    raw_data[k] = llm_data[k]
        
        # 4. Normalization Layer
        raw_data["amount"] = normalize_amount(raw_data.get("amount"))
        raw_data["billing_date"] = normalize_date(raw_data.get("billing_date"))
        
        # 5. Validation Layer via Pydantic
        try:
            validated_data = InvoiceData(**raw_data)
        except ValidationError as e:
            print(f"Validation error for {filename}: {e}")
            # Even if validation fails on types, construct it manually or skip
            # Pydantic may complain if we don't handle Optional properly
            # In our schema everything is optional though.
            validated_data = InvoiceData(
                name=raw_data.get("name"),
                invoice_number=raw_data.get("invoice_number"),
                amount=raw_data.get("amount"), # Ensure these are floats
                billing_date=raw_data.get("billing_date")
            )
            
        extracted_data_list.append(validated_data)
        
    if not extracted_data_list:
        raise HTTPException(status_code=400, detail="Could not extract data from the provided files.")
        
    # 6. Excel Output Layer
    output_filename = f"invoices_{uuid.uuid4().hex[:8]}.xlsx"
    file_path = create_excel_report(extracted_data_list, output_path=output_filename)
    
    # Send cleanup info to background task
    background_tasks.add_task(clean_temp_file, file_path)
    
    return FileResponse(
        path=file_path,
        filename="extracted_invoices.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
