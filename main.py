import uvicorn
from fastapi import FastAPI
from routes.extract import router as extract_router

app = FastAPI(
    title="Smart Invoice Data Extractor",
    description="Extracts structured data from WiFi bills and exports to Excel",
    version="1.0.0"
)

app.include_router(extract_router, tags=["Invoice Extraction"])

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Smart Invoice Data Extractor is running."}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
