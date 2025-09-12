from pathlib import Path
from app.ingestion.pipeline import load_documents_from_paths

def test_parsers_roundtrip(tmp_path):
    csv = tmp_path / "t.csv"
    csv.write_text("a,b\n1,2\n3,4\n")
    docs = load_documents_from_paths([csv])
    assert docs and "a,b" in docs[0].text
