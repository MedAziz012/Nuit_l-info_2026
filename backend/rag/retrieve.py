
from backend.rag.config import collection


def retrieve_knowledge(
    question: str,
    n_results: int = 5,
    source_type: str | None = None,
    document_type: str | None = None,
    subject: str | None = None,
    categories: list[str] | None = None
):
    filters = []

    if source_type:
        filters.append({"source_type": source_type})

    if document_type:
        filters.append({"document_type": document_type})

    if subject:
        filters.append({"subject": subject})

    if categories:
        filters.append({"category": {"$in": categories}})

    query_options = {
        "query_texts": [question],
        "n_results": n_results
    }

    if len(filters) == 1:
        query_options["where"] = filters[0]
    elif len(filters) > 1:
        query_options["where"] = {"$and": filters}

    results = collection.query(**query_options)

    retrieved_chunks = []
    seen_chunks = set()

    for document, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        chunk_key = (
            metadata.get("source_path"),
            metadata.get("chunk_index")
        )

        if chunk_key in seen_chunks:
            continue

        seen_chunks.add(chunk_key)

        retrieved_chunks.append({
            "content": document,
            "source": metadata.get("source_file"),
            "category": metadata.get("category"),
            "source_type": metadata.get("source_type"),
            "document_type": metadata.get("document_type"),
            "subject": metadata.get("subject"),
            "chunk_index": metadata.get("chunk_index"),
            "distance": distance
        })

    return retrieved_chunks
