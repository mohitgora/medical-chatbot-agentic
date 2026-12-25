import argparse
import hashlib
import time
from pathlib import Path

import pymupdf as fitz

from app.knowledge import ensure_index, embed


BATCH_SIZE = 20
EMBEDDING_DIMENSION = 1024
BATCH_DELAY = 15
MAX_RETRIES = 5


# Split PDF text into overlapping chunks
def chunks(text, size=1100, overlap=180):

    text = " ".join(text.split())
    step = size - overlap

    return [
        text[i:i + size]
        for i in range(0, len(text), step)
        if len(text[i:i + size]) > 80
    ]


# Generate embeddings and upload to Pinecone
def upload_batch(index, batch):

    # Check already uploaded chunks
    existing = index.fetch(
        ids=[b[0] for b in batch]
    )

    existing_ids = set(existing.vectors.keys())

    pending = [
        b for b in batch
        if b[0] not in existing_ids
    ]

    skipped = len(batch) - len(pending)

    if skipped:
        print(f"Already indexed chunks skipped: {skipped}")

    if not pending:
        return 0, skipped

    for attempt in range(MAX_RETRIES):

        try:

            texts = [b[1] for b in pending]

            # Control Gemini API rate limit
            print(
                f"Waiting {BATCH_DELAY} seconds "
                "before generating embeddings...",
                flush=True
            )

            time.sleep(BATCH_DELAY)

            vectors = embed(texts)

            # Validate embedding count
            if len(vectors) != len(pending):
                raise ValueError("Embedding count mismatch")

            # Validate embedding dimensions
            for vector in vectors:

                if len(vector) != EMBEDDING_DIMENSION:

                    raise ValueError(
                        f"Expected {EMBEDDING_DIMENSION} dimensions, "
                        f"received {len(vector)}"
                    )

            # Upload vectors to Pinecone
            index.upsert(
                vectors=[
                    {
                        "id": b[0],
                        "values": v,
                        "metadata": b[2]
                    }
                    for b, v in zip(pending, vectors)
                ]
            )

            return len(pending), skipped

        except Exception as error:

            print(
                f"Attempt {attempt + 1}/{MAX_RETRIES} "
                f"failed: {error}",
                flush=True
            )

            error_message = str(error).lower()

            # Retry temporary API errors only
            retryable = any(
                word in error_message
                for word in [
                    "429",
                    "resource_exhausted",
                    "503",
                    "502",
                    "504",
                    "500",
                    "timeout",
                    "temporarily unavailable"
                ]
            )

            if not retryable or attempt == MAX_RETRIES - 1:
                raise

            wait_time = min(30 * (2 ** attempt), 120)

            print(
                f"Retrying after {wait_time} seconds...",
                flush=True
            )

            time.sleep(wait_time)


# Main ingestion function
def main():

    parser = argparse.ArgumentParser(
        description="SochAI Medical PDF Ingestion"
    )

    parser.add_argument(
        "--pdf",
        default="data/medicine book.pdf"
    )

    args = parser.parse_args()

    pdf = Path(args.pdf)

    if not pdf.is_file():
        raise SystemExit(f"PDF not found: {pdf}")

    print("=" * 50)
    print("SochAI - Medical Knowledge Ingestion")
    print("=" * 50)

    print(f"PDF: {pdf.name}")
    print(f"Batch size: {BATCH_SIZE}")
    print(f"Batch delay: {BATCH_DELAY} seconds")
    print(f"Embedding dimension: {EMBEDDING_DIMENSION}")

    # Connect to Pinecone
    index = ensure_index()

    print("Pinecone index connected")

    # Verify Pinecone dimension
    stats = index.describe_index_stats()

    if stats.dimension != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Pinecone dimension is {stats.dimension}, "
            f"expected {EMBEDDING_DIMENSION}"
        )

    total_chunks = 0
    skipped_chunks = 0
    skipped_pages = 0
    batch = []

    # Open PDF
    with fitz.open(pdf) as doc:

        total_pages = len(doc)

        print(f"Total pages: {total_pages}")
        print("Starting ingestion...\n")

        for page_number, page in enumerate(doc, start=1):

            text = page.get_text()

            if not text.strip():

                skipped_pages += 1
                continue

            page_chunks = chunks(text)

            for part, content in enumerate(
                page_chunks, start=1
            ):

                # Generate unique chunk ID
                key = hashlib.sha256(
                    f"{pdf.name}:{page_number}:{part}:{content}"
                    .encode("utf-8")
                ).hexdigest()

                # Store chunk metadata
                metadata = {
                    "page": page_number,
                    "text": content,
                    "file": pdf.name
                }

                batch.append(
                    (key, content, metadata)
                )

                # Upload when batch is full
                if len(batch) >= BATCH_SIZE:

                    uploaded, skipped = upload_batch(
                        index, batch
                    )

                    total_chunks += uploaded
                    skipped_chunks += skipped

                    batch = []

                    print(
                        f"Page: {page_number}/{total_pages} | "
                        f"New chunks: {total_chunks} | "
                        f"Skipped chunks: {skipped_chunks}",
                        flush=True
                    )

            # Page progress
            if page_number % 50 == 0:

                print(
                    f"Processed pages: "
                    f"{page_number}/{total_pages}",
                    flush=True
                )

        # Upload remaining chunks
        if batch:

            uploaded, skipped = upload_batch(
                index, batch
            )

            total_chunks += uploaded
            skipped_chunks += skipped

    print("\n" + "=" * 50)
    print("Ingestion complete!")
    print(f"PDF: {pdf.name}")
    print(f"Total pages: {total_pages}")
    print(f"New uploaded chunks: {total_chunks}")
    print(f"Already indexed chunks: {skipped_chunks}")
    print(f"Total processed chunks: {total_chunks + skipped_chunks}")
    print(f"Skipped empty pages: {skipped_pages}")
    print("=" * 50)


if __name__ == "__main__":
    main()