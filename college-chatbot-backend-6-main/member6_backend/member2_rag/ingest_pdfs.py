
import json
from pathlib import Path

import fitz  # PyMuPDF

BASE_DIR = Path(__file__).parent
PDF_DIR = BASE_DIR / "data" / "pdfs"
INDEX_DIR = BASE_DIR / "data" / "faiss_index"
METADATA_FILE = INDEX_DIR / "metadata.json"


def split_text(text, chunk_size=800, overlap=150):
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end]).strip()

        if chunk:
            chunks.append(chunk)

        if end == len(words):
            break

        start = end - overlap

    return chunks


def ingest_pdfs():
    if not PDF_DIR.exists():
        print(f"PDF folder not found: {PDF_DIR}")
        return

    pdf_files = list(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in:", PDF_DIR)
        return

    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    if METADATA_FILE.exists():
        with open(METADATA_FILE, "r", encoding="utf-8") as file:
            existing_chunks = json.load(file)
    else:
        existing_chunks = []

    existing_keys = {
        (
            chunk.get("source", "").lower(),
            chunk.get("page"),
            chunk.get("text", "").strip()
        )
        for chunk in existing_chunks
    }

    new_chunks = []

    for pdf_path in pdf_files:
        print(f"\nReading: {pdf_path.name}")

        try:
            with fitz.open(pdf_path) as document:
                for page_number, page in enumerate(document, start=1):
                    text = page.get_text("text").strip()

                    if not text:
                        continue

                    for chunk_text in split_text(text):
                        key = (
                            pdf_path.name.lower(),
                            page_number,
                            chunk_text.strip()
                        )

                        if key in existing_keys:
                            continue

                        new_chunks.append({
                            "text": chunk_text,
                            "source": pdf_path.name,
                            "page": page_number
                        })

                        existing_keys.add(key)

        except Exception as error:
            print(f"Could not read {pdf_path.name}: {error}")

    if not new_chunks:
        print("\nNo new chunks found.")
        print("Existing metadata was not changed.")
        return

    updated_chunks = existing_chunks + new_chunks

    temp_file = METADATA_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(
            updated_chunks,
            file,
            ensure_ascii=False,
            indent=2
        )

    temp_file.replace(METADATA_FILE)

    print("\n==============================")
    print("PDF ingestion completed")
    print("PDF files:", len(pdf_files))
    print("Existing chunks:", len(existing_chunks))
    print("New chunks:", len(new_chunks))
    print("Total chunks:", len(updated_chunks))
    print("Metadata:", METADATA_FILE)
    print("==============================")


if __name__ == "__main__":
    ingest_pdfs()