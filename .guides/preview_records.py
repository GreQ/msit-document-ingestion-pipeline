import json
from pathlib import Path


path = Path("chunks.jsonl")

if not path.exists():
    raise SystemExit("chunks.jsonl does not exist yet. Run python3 ingestion.py first.")

for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
    record = json.loads(line)
    embedding = record.get("embedding", [])
    preview = record.get("text", "")[:90]
    if len(record.get("text", "")) > 90:
        preview += "..."

    print(f"{line_number}. {record.get('id')} | {record.get('source')} | category={record.get('category')} | chunk={record.get('chunk_index')}")
    print(f"   text: {preview}")
    print(f"   embedding dimensions: {len(embedding)}")
