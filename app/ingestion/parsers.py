from typing import List
from pathlib import Path
import pandas as pd
from llama_index.core import Document
from pypdf import PdfReader

def parse_pdf(path: Path) -> List[Document]:
    text = ""
    try:
        reader = PdfReader(str(path))
        for page in reader.pages:
            text += page.extract_text() or ""
    except Exception:
        # fallback: treat as binary path and rely downstream
        text = f"[PDF file at {path}]"
    meta = {"source": str(path.name), "type": "pdf"}
    return [Document(text=text, metadata=meta)]

def parse_csv(path: Path) -> List[Document]:
    df = pd.read_csv(path)
    text = df.to_csv(index=False)
    meta = {"source": str(path.name), "type": "csv"}
    return [Document(text=text, metadata=meta)]

def parse_excel(path: Path) -> List[Document]:
    dfs = pd.read_excel(path, sheet_name=None)
    docs = []
    for sheet, df in dfs.items():
        text = df.to_csv(index=False)
        meta = {"source": str(path.name), "sheet": sheet, "type": "excel"}
        docs.append(Document(text=text, metadata=meta))
    return docs
