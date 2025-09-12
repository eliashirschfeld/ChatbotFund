from fastapi import FastAPI
from pydantic import BaseModel
from pathlib import Path
import re
from pdfminer.high_level import extract_text

app = FastAPI(title="MCP-like PDF Value Extractor (Demo)")

UPLOAD_MOUNT = Path("/srv/uploads")

class ExtractRequest(BaseModel):
    file_name: str
    fields: list[str] = []

class ExtractResponse(BaseModel):
    ok: bool
    values: dict

# Very naive regex-based extractors for demo purposes
REGEXES = {
    "invoice_number": r"(?:invoice\s*no\.?|invoice\s*#|inv\s*#)\s*([A-Z0-9-]+)",
    "invoice_date": r"(?:invoice\s*date|date\s*of\s*invoice)\s*[:\-]?\s*(\d{4}-\d{2}-\d{2}|\d{2}[./-]\d{2}[./-]\d{4})",
    "total_amount": r"(?:total\s*amount|amount\s*due|total)\s*[:\-]?\s*([€$£]?[\d,.]+)",
}

@app.post("/extract", response_model=ExtractResponse)
def extract_values(req: ExtractRequest):
    pdf_path = UPLOAD_MOUNT / req.file_name
    if not pdf_path.exists():
        return ExtractResponse(ok=False, values={"error": "file not found"})
    try:
        text = extract_text(str(pdf_path))
    except Exception as e:
        return ExtractResponse(ok=False, values={"error": f"parse failed: {e}"})
    values = {}
    lower = text.lower()
    for field in req.fields or ["invoice_number", "invoice_date", "total_amount"]:
        pattern = REGEXES.get(field)
        if not pattern: 
            continue
        m = re.search(pattern, lower, flags=re.IGNORECASE)
        if m:
            values[field] = m.group(1).strip()
    return ExtractResponse(ok=True, values=values)
