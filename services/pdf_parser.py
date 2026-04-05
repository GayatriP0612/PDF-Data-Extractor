import pdfplumber
import io
from services.ocr import extract_text_from_image

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extracts text from a PDF. If no text is found, assumes it's a scanned PDF
    and falls back to OCR on the first page page-by-page.
    """
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                else:
                    # Fallback to OCR if no text found on page
                    img = page.to_image(resolution=300)
                    # Convert to bytes
                    img_byte_arr = io.BytesIO()
                    img.original.save(img_byte_arr, format='PNG')
                    img_bytes = img_byte_arr.getvalue()
                    
                    ocr_text = extract_text_from_image(img_bytes)
                    text += ocr_text + "\n"
    except Exception as e:
        print(f"PDF Parse Error: {e}")
        
    return text

def parse_document(file_bytes: bytes, filename: str) -> str:
    """
    Handles routing to the appropriate parser based on file extension.
    """
    ext = filename.lower().split('.')[-1]
    
    if ext == 'pdf':
        return extract_text_from_pdf(file_bytes)
    elif ext in ['png', 'jpg', 'jpeg', 'tiff', 'bmp']:
        return extract_text_from_image(file_bytes)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
