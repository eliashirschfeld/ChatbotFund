from typing import Dict, List
import httpx, os
from app.config import settings

class MCPPdfClient:
    def __init__(self, base_url: str | None = None):
        self.base_url = base_url or settings.mcp_pdf_server_url

    async def extract(self, file_name: str, fields: List[str]) -> Dict:
        url = f"{self.base_url}/extract"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json={"file_name": file_name, "fields": fields})
            resp.raise_for_status()
            return resp.json()
