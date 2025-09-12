from typing import List, Dict, Any
from app.mcp.client import MCPPdfClient

async def extract_pdf_values(file_name: str, fields: List[str]) -> Dict[str, Any]:
    client = MCPPdfClient()
    data = await client.extract(file_name, fields)
    if not data.get("ok"):
        return {"error": data.get("values", {}).get("error", "unknown error")}
    return data.get("values", {})
