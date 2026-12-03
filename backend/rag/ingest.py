
from pathlib import Path
import chromadb
import re


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DOCUMENTS_DIR = BASE_DIR / "documents"
DB_DIR = BASE_DIR / "chroma_db"

COLLECTION_NAME = "museum_knowledge"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

LANGUAGE = "en"
VERSION = "1.0"


# ==========================================
# 2. CHROMADB CONNECTION
# ==========================================

client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


# ==========================================
# 3. DOCUMENT METADATA
# ==========================================


def build_metadata(file_path, chunk_index, total_chunks):
    relative_path = file_path.relative_to(DOCUMENTS_DIR)
    filename = file_path.stem.lower()

    if "real_knowledge" in relative_path.parts:
        source_type = "real_knowledge"
        category = filename
        document_type = "technical_reference"
        subject = filename

    elif "fictional_knowledge" in relative_path.parts:
        source_type = "fictional_knowledge"

        if filename == "memorypatch":
            category = "health"
            document_type = "fictional_invention"
            subject = "memorypatch"

        elif filename == "museum-rules":
            category = "museum"
            document_type = "museum_guidelines"
            subject = "museum"

        else:
            category = "unclassified"
            document_type = "fictional_reference"
            subject = filename

    else:
        source_type = "unclassified"
        category = filename
        document_type = "general_reference"
        subject = filename

    return {
        "category": category,
        "source_type": source_type,
        "document_type": document_type,
        "subject": subject,
        "language": LANGUAGE,
        "version": VERSION,
        "source_file": file_path.name,
        "source_path": relative_path.as_posix(),
        "chunk_index": chunk_index,
        "total_chunks": total_chunks
    }



# ==========================================
# 4. TEXT CHUNKING
# ==========================================


def split_into_chunks(text, chunk_size=1200):
    # Preserve paragraph and heading boundaries
    paragraphs = [
        p.strip()
        for p in re.split(r"\n\s*\n", text)
        if p.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        # Handle unusually long paragraphs by splitting into sentences
        if len(paragraph) > chunk_size:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            sentences = re.split(r"(?<=[.!?])\s+", paragraph)
            
            for sentence in sentences:
                if len(current_chunk) + len(sentence) + 1 <= chunk_size:
                    current_chunk += " " + sentence if current_chunk else sentence
                else:
                    if current_chunk:
                        chunks.append(current_chunk)
                    current_chunk = sentence

            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            continue

        # Add complete paragraphs to the current chunk
        if len(current_chunk) + len(paragraph) + 2 <= chunk_size:
            current_chunk += "\n\n" + paragraph if current_chunk else paragraph
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks

# ==========================================
# 5. DOCUMENT INGESTION
# ==========================================

def ingest_document(file_path):

    print(f"\nProcessing: {file_path.name}")

    # Read document
    text = file_path.read_text(
        encoding="utf-8"
    )

    if not text.strip():
        print("Skipped: document is empty.")
        return 0

    # Split document
    chunks = split_into_chunks(text)

    if not chunks:
        print("Skipped: no chunks generated.")
        return 0

    relative_path = file_path.relative_to(DOCUMENTS_DIR)
    source_path = relative_path.as_posix()

    # Remove previous chunks for this document.
    # This prevents outdated chunks after re-ingestion.
    collection.delete(
        where={"source_path": source_path}
    )

    ids = []
    documents = []
    metadatas = []

    for index, chunk in enumerate(chunks):

        # Unique ID for each document chunk
        chunk_id = f"{source_path.replace('/', '_')}_{index}"

        metadata = build_metadata(
            file_path,
            index,
            len(chunks)
        )

        ids.append(chunk_id)
        documents.append(chunk)
        metadatas.append(metadata)

    # Store chunks and generate embeddings
    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    print(f"Category: {metadatas[0]['category']}")
    print(f"Source type: {metadatas[0]['source_type']}")
    print(f"Chunks stored: {len(chunks)}")

    return len(chunks)


# ==========================================
# 6. MAIN INGESTION FUNCTION
# ==========================================

def ingest_documents():

    print("=" * 45)
    print("       MUSEUM KNOWLEDGE INGESTION")
    print("=" * 45)

    if not DOCUMENTS_DIR.exists():
        print("Error: documents directory not found.")
        return

    # Find all text documents recursively
    files = sorted(
        DOCUMENTS_DIR.rglob("*.txt")
    )

    if not files:
        print("No .txt documents found.")
        return

    print(f"Documents found: {len(files)}")

    total_chunks = 0

    for file_path in files:
        try:
            total_chunks += ingest_document(file_path)

        except Exception as error:
            print(f"Error processing {file_path.name}: {error}")

    print("\n" + "=" * 45)
    print("          INGESTION SUMMARY")
    print("=" * 45)

    print(f"Documents discovered: {len(files)}")
    print(f"Chunks processed: {total_chunks}")
    print(f"Chunks in database: {collection.count()}")

    print("\nIngestion completed.")


# ==========================================
# 7. EXECUTION
# ==========================================

if __name__ == "__main__":
    ingest_documents()
