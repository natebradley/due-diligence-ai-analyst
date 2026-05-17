from pathlib import Path
from typing import Any

import chromadb

from src.llm_client import embed_query, embed_texts


CHROMA_PATH = Path("data/chroma")
DEFAULT_COLLECTION_NAME = "uploaded_documents"
MEMO_SECTION_QUERIES = {
    "document overview": "document overview document type purpose summary transaction agreement report",
    "key parties": "key parties parties buyer seller borrower lender customer vendor counterparty",
    "important dates": "important dates effective date termination closing renewal deadline maturity",
    "key obligations or terms": "key obligations terms covenants duties deliverables restrictions conditions",
    "financial commitments or amounts": "financial commitments amounts fees price payment revenue liabilities damages",
    "legal proceedings or disputes": "legal proceedings disputes litigation claims arbitration investigations enforcement",
    "risks and red flags": "risks red flags warnings exceptions limitations liabilities termination breach default",
    "missing information / unknowns": "missing information unknowns not provided unavailable pending incomplete assumptions",
}


def get_chroma_client():
    CHROMA_PATH.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_PATH))


def build_vector_store(
    chunks: list[Any], collection_name: str = DEFAULT_COLLECTION_NAME
) -> None:
    client = get_chroma_client()

    try:
        client.delete_collection(collection_name)
    except Exception:
        pass

    collection = client.get_or_create_collection(name=collection_name)
    clean_chunks = []
    metadatas = []
    for index, chunk in enumerate(chunks, start=1):
        if isinstance(chunk, dict):
            text = chunk.get("text", "").strip()
            metadata = {
                "source_file": chunk.get("source_file", "Unknown source"),
                "page_number": chunk.get("page_number", "Unknown page"),
                "chunk_index": chunk.get("chunk_index", index),
            }
        else:
            text = str(chunk).strip()
            metadata = {
                "source_file": "Unknown source",
                "page_number": "Unknown page",
                "chunk_index": index,
            }

        if text:
            clean_chunks.append(text)
            metadatas.append(metadata)

    if not clean_chunks:
        return

    embeddings = embed_texts(clean_chunks)
    ids = [f"chunk-{index}" for index in range(len(clean_chunks))]

    collection.add(
        ids=ids,
        documents=clean_chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def retrieve_relevant_chunks(
    query: str, top_k: int = 5, collection_name: str = DEFAULT_COLLECTION_NAME
) -> list[dict[str, Any]]:
    if not query.strip():
        return []

    client = get_chroma_client()

    try:
        collection = client.get_collection(name=collection_name)
    except Exception:
        return []

    query_embedding = embed_query(query)
    if not query_embedding:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    documents = results.get("documents") or []
    if not documents:
        return []

    metadatas = results.get("metadatas") or [[]]
    distances = results.get("distances") or [[]]
    retrieved_chunks = []

    for index, chunk in enumerate(documents[0]):
        if not chunk:
            continue

        metadata = metadatas[0][index] if index < len(metadatas[0]) else {}
        distance = distances[0][index] if index < len(distances[0]) else None
        retrieved_chunks.append(
            {
                "text": chunk,
                "source_file": metadata.get("source_file", "Unknown source"),
                "page_number": metadata.get("page_number", "Unknown page"),
                "chunk_index": metadata.get("chunk_index", "Unknown chunk"),
                "distance": distance,
            }
        )

    return retrieved_chunks


def retrieve_memo_section_context(
    top_k_per_section: int = 4,
    collection_name: str = DEFAULT_COLLECTION_NAME,
) -> dict[str, list[dict[str, Any]]]:
    section_context = {}

    for section, query in MEMO_SECTION_QUERIES.items():
        section_context[section] = retrieve_relevant_chunks(
            query=query,
            top_k=top_k_per_section,
            collection_name=collection_name,
        )

    return section_context
