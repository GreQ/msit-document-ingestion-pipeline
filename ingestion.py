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


#client = OpenAI()


def discover_files(folder):
    """Return supported source files in a predictable order."""
    supported_files = []

    for path in folder.iterdir():
        if path.is_file() and path.suffix in [".md", ".txt"]:
            supported_files.append(path)

    return sorted(supported_files)


def clean_text(text):
    """Remove messy spacing and noise while keeping paragraph breaks."""
    # remove the UTF-8 byte order mark, also when it was read as mojibake
    text = text.replace("\ufeff", "").replace("\u00ef\u00bb\u00bf", "")
    # 1. split into paragraphs: a blank line (possibly holding spaces) separates them
    paragraphs = re.split(r"\n\s*\n", text)
    cleaned = []
    for paragraph in paragraphs:
        # remove repeated slash noise such as //////
        paragraph = re.sub(r"/{2,}", " ", paragraph)
        # 2. collapse runs of spaces/tabs to one space, trim the ends
        paragraph = re.sub(r"[ \t]+", " ", paragraph).strip()
        # 3. keep only non-empty paragraphs
        if paragraph:
            cleaned.append(paragraph)
    return "\n\n".join(cleaned)


def split_text(text, chunk_size=40):
    """Split cleaned text into word chunks of at most chunk_size words."""
    # a chunk must hold at least one word, so invalid sizes are raised to 1
    chunk_size = max(1, chunk_size)
    # 1. split text into words
    words = text.split()
    # 2. group them into chunks of at most chunk_size words
    chunks = []
    for start in range(0, len(words), chunk_size):
        chunk_words = words[start:start + chunk_size]
        chunks.append(" ".join(chunk_words))
    return chunks

def embed_text(text):
    """Create an OpenAI embedding for one chunk of text."""
    # 1. ask the embeddings endpoint for a vector for this text
    response = client.embeddings.create(
        model="openai/text-embedding-3-small",
        # model="text-embedding-3-small",
        input=text,
    )
    # 2. one input string gives one result, so take the first one
    return response.data[0].embedding


def build_records(folder):
    """Create searchable vector records from every supported file."""
    records = []

    for path in discover_files(folder):
        cleaned = clean_text(path.read_text(encoding="utf-8"))

        if cleaned == "":
            continue

        chunks = split_text(cleaned, 4)

        for index, chunk in enumerate(chunks, start=1):
            records.append({
                "id": f"{path.stem}-{index}",
                "source": path.name,
                "category": path.stem,
                "chunk_index": index,
                "text": chunk,
                "embedding": embed_text(chunk),
            })

    return records


def write_jsonl(output_path, records):
    """Write one JSON record per line."""
    with output_path.open("w", encoding="utf-8") as output_file:
        for record in records:
            output_file.write(json.dumps(record) + "\n")


def preview_records(records):
    """Print id, source and the first 80 characters of each record's text."""
    for record in records:
        print(f"{record['id']} | {record['source']} | {record['text'][:80]}")


def main():
    """Build records from docs and write chunks.jsonl."""
    records = build_records(Path("docs"))
    write_jsonl(Path("chunks.jsonl"), records)
    print(f"Wrote {len(records)} records to chunks.jsonl")
    preview_records(records)


if __name__ == "__main__":
    main()
