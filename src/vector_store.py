from pathlib import Path

import chromadb

from src.llm_client import embed_query, embed_texts


CHROMA_PATH = Path("data/chroma")
DEFAULT_COLLECTION_NAME = "uploaded_documents"


def get_chroma_client():
    CHROMA_PATH.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_PATH))


def build_vector_store(
    chunks: list[str], collection_name: str = DEFAULT_COLLECTION_NAME
) -> None:
    client = get_chroma_client()

    try:
        client.delete_collection(collection_name)
    except Exception:
        pass

    collection = client.get_or_create_collection(name=collection_name)
    clean_chunks = [chunk for chunk in chunks if chunk.strip()]

    if not clean_chunks:
        return

    embeddings = embed_texts(clean_chunks)
    ids = [f"chunk-{index}" for index in range(len(clean_chunks))]

    collection.add(
        ids=ids,
        documents=clean_chunks,
        embeddings=embeddings,
    )


def retrieve_relevant_chunks(
    query: str, top_k: int = 5, collection_name: str = DEFAULT_COLLECTION_NAME
) -> list[str]:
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
        include=["documents"],
    )

    documents = results.get("documents") or []
    if not documents:
        return []

    return [chunk for chunk in documents[0] if chunk]
