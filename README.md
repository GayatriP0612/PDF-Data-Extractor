# Smart Invoice Data Extractor with Excel Export

This is a FastAPI-based robust backend service that extracts structured information from WiFi bills (PDFs and Images) and returns an Excel file (.xlsx) with the compiled data. It utilizes a hybrid extraction method, primarily using regular expressions, but dynamically failing over to **Google Gemini API** for semantic text understanding when keywords vary or are missed.

## Features
- **Document Processing**: Tesseract OCR for images and scanned PDFs, `pdfplumber` for native PDFs.
- **Hybrid Extraction**: First tries regex. Falls back to Gemini LLM for high accuracy when encountering varied naming conventions (e.g., "Amount Due" vs "Total Payable").
- **Robust Pipeline**: Includes components for text extraction, dynamic structured formatting, data typing/normalization, and validation using Pydantic.
- **Direct Excel Export**: Emits an actual `.xlsx` file immediately upon successful extraction, completely configured in memory through `openpyxl`.
- **Batch Processing**: Multiple files can be passed at once to produce a multi-row Excel file.

## Project Structure
```text
i-Expense/
│── main.py                   # FastAPI Application Entry
│── routes/
│     └── extract.py          # /extract endpoint logic
│── services/
│     ├── pdf_parser.py       # Interacts with pdfplumber and diverts to OCR if needed
│     ├── ocr.py              # pytesseract Image-to-Text translation
│     ├── gemini_service.py   # LLM Text-to-JSON Pipeline
│     └── excel_exporter.py   # Excel Workbook Builder
│── utils/
│     ├── normalization.py    # Type Casting (e.g., string date to `YYYY-MM-DD`)
│     └── regex_extractor.py  # Regex matching for fallback validation
│── models/
│     └── schema.py           # Pydantic schema validation
```

## Setup Instructions

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *Note: Ensure Tesseract-OCR is installed on your OS environment. For Windows, download the installer and add its path to your Environment Variables, or provide the executable route in `pytesseract`.*

2. **Environment Variables:**
   Set up your API Keys inside the `.env` file!
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

3. **Run the Server Locally**:
   ```bash
   uvicorn main:app --reload
   ```
   The backend will be live on `http://127.0.0.0:8000`. Keep this terminal window open.

---

## 🧪 Testing via cURL or Postman

### cURL Example
To upload an invoice and download the resulting Excel file to a local `output.xlsx` file, run the following in your terminal:

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "accept: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@/path/to/your/wifi-bill.pdf" \
  --output extracted_invoices.xlsx
```
*Note: The `--output extracted_invoices.xlsx` tells curl to save the binary Excel response directly to your disk.*

### Postman Example

1. Open Postman and create a new request.
2. Select **POST** as the method and use `http://127.0.0.1:8000/extract`.
3. Go to the **Body** tab and select **form-data**.
4. In the `Key` column, type `files`. Hover over the `files` cell and change the type from `Text` to `File`.
5. Under `Value`, click **Select Files** and upload your sample invoice PDF or Image. (You can add multiple `files` keys to test batch processing).
6. Click **Send**!
7. **To download**: Postman defaults to displaying preview mode. Click **Save Response > Save to a file** located on the right side of the response pane to download your `extracted_invoices.xlsx` file directly to your device. 

## ⚙️ How everything flows

1. **Upload**: Endpoints accept files (PDFs/Images).
2. **Text Generation Layer**: PyMuPdf/`pdfplumber` analyzes PDFs. If text is missing, OCR handles interpretation.
3. **Regex Extraction**: System makes a quick regex pass checking for basic elements.
4. **LLM Extraction**: Any variables remaining un-extracted are piped through `google-generativeai` utilizing the 2.5-pro LLM via custom prompting.
5. **Normalization Layer**: Python utility classes correctly convert string numbers back to floats and attempt format validations on dates via `datetime.strptime()`.
6. **Delivery**: The payload populates openpyxl and produces a streamable Excel response right into the user's hands.
"# PDF-Data-Extractor" 
