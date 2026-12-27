import os
import json
import re
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

client = OpenAI(api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL)


def discover_files(folder):
    """Return supported source files in a predictable order."""
    supported_files = []

    for path in folder.iterdir():
        if path.is_file() and path.suffix in [".md", ".txt"]:
            supported_files.append(path)

    return sorted(supported_files)


def clean_text(text):
    """Remove messy spacing while keeping paragraph breaks."""
    # TODO: split the text into paragraphs.
    # TODO: remove repeated spaces and tabs inside each paragraph.
    # TODO: join non-empty paragraphs with one blank line.

    return text


def split_text(text, chunk_size=40):
    """Split cleaned text into word chunks."""
    # TODO: split text into words.
    # TODO: return chunks with at most chunk_size words each.

    return 


def embed_text(text):
    """Create an OpenAI embedding for one chunk of text."""
    # TODO: Call client.embeddings.create() with:
    # model="text-embedding-3-small"
    # input=text
    # TODO: Return response.data[0].embedding.
    return []



def build_records(folder):
    """Create searchable vector records from every supported file."""
    records = []

    for path in discover_files(folder):
        cleaned = clean_text(path.read_text(encoding="utf-8"))

        if cleaned == "":
            continue

        chunks = split_text(cleaned)

        for index, chunk in enumerate(chunks, start=1):
            # TODO: append a record with id, source, category,
            # chunk_index, text, and embedding.
            records.append({
                "id": "",
                "source": "",
                "category": "",
                "chunk_index": 0,
                "text": "",
                "embedding": [],
            })

    return records


def write_jsonl(output_path, records):
    """Write one JSON record per line."""
    with output_path.open("w", encoding="utf-8") as output_file:
        for record in records:
            output_file.write(json.dumps(record) + "\n")


def main():
    """Build records from docs and write chunks.jsonl."""
    records = build_records(Path("docs"))
    write_jsonl(Path("chunks.jsonl"), records)
    print(f"Wrote {len(records)} records to chunks.jsonl")


if __name__ == "__main__":
    main()

