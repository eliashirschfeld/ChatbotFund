from typing import List
from pathlib import Path
from llama_index.core import Document
from app.ingestion.parsers import parse_pdf, parse_csv, parse_excel

def load_documents_from_paths(paths: List[Path]) -> List[Document]:
    docs: List[Document] = []
    for p in paths:
        if p.suffix.lower() == ".pdf":
            docs.extend(parse_pdf(p))
        elif p.suffix.lower() in [".csv"]:
            docs.extend(parse_csv(p))
        elif p.suffix.lower() in [".xls", ".xlsx"]:
            docs.extend(parse_excel(p))
        else:
            # generic text
            text = p.read_text(errors="ignore")
            docs.append(Document(text=text, metadata={"source": p.name, "type": "text"}))
    return docs
