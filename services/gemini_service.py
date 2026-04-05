import os
import json
import google.generativeai as genai
from models.schema import InvoiceData
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

model = genai.GenerativeModel('gemini-2.5-pro') # Using Gemini 2.5 Pro 

def extract_invoice_data_with_llm(text: str) -> dict:
    """
    Uses Gemini API to semantically extract invoice data from unstructured text.
    Returns a dictionary matching the schema.
    """
    prompt = f"""
    You are an expert data extractor. Extract the following information from the provided WiFi bill/invoice text.
    
    Required Fields:
    1. "name": The customer's name.
    2. "invoice_number": The invoice number, statement number, bill no, or similar identifier.
    3. "amount": The total amount payable, final amount, or amount due (just the number).
    4. "billing_date": The billing cycle date, invoice date, etc., formatted EXACTLY as YYYY-MM-DD.
    
    Return the result strictly as a valid JSON object matching this schema:
    {{
        "name": "string or null",
        "invoice_number": "string or null",
        "amount": 123.45 (number or null),
        "billing_date": "YYYY-MM-DD or null"
    }}
    
    Do not include any formatting like markdown ```json blocks. Just output the raw JSON string.
    
    Invoice Text:
    '''
    {text}
    '''
    """
    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                # Ensure JSON output format if possible, otherwise rely on prompt instructions
                response_mime_type="application/json",
            )
        )
        
        response_text = response.text.strip()
        
        # In case the model returns markdown JSON block despite instructions
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
            
        data = json.loads(response_text)
        return data

    except Exception as e:
        print(f"Gemini API Error: {e}")
        # Return empty dictionary if extraction fails, fallback will handle it
        return {}
