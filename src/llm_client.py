from openai import OpenAI
from typing import Any

from src.config import (
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_BASE_URL,
    AZURE_OPENAI_CHAT_DEPLOYMENT,
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
)


def get_openai_client() -> OpenAI:
    return OpenAI(
        api_key=AZURE_OPENAI_API_KEY,
        base_url=AZURE_OPENAI_BASE_URL,
    )


def test_chat_completion() -> str:
    client = get_openai_client()

    response = client.chat.completions.create(
        model=AZURE_OPENAI_CHAT_DEPLOYMENT,
        messages=[
            {
                'role': 'system',
                'content': 'You are a concise assistant for testing Azure OpenAI connectivity.',
            },
            {
                'role': 'user',
                'content': 'Reply with one short sentence confirming that the connection works.',
            },
        ],
    )

    return response.choices[0].message.content


def test_embedding() -> int:
    client = get_openai_client()

    response = client.embeddings.create(
        model=AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
        input='This is a short test sentence for embeddings.',
    )

    return len(response.data[0].embedding)


def embed_texts(texts: list[str]) -> list[list[float]]:
    clean_texts = [text for text in texts if text.strip()]
    if not clean_texts:
        return []

    client = get_openai_client()
    response = client.embeddings.create(
        model=AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
        input=clean_texts,
    )

    return [item.embedding for item in response.data]


def embed_query(text: str) -> list[float]:
    embeddings = embed_texts([text])
    if not embeddings:
        return []

    return embeddings[0]


def answer_with_context(question: str, context_chunks: list[Any]) -> str:
    context = "\n\n".join(
        (
            f"[Source {index + 1}: "
            f"{chunk.get('source_file', 'Unknown source')}, "
            f"page {chunk.get('page_number', 'Unknown page')}, "
            f"chunk {chunk.get('chunk_index', 'Unknown chunk')}]\n"
            f"{chunk.get('text', '')}"
        )
        for index, chunk in enumerate(context_chunks)
    )
    sources = "\n".join(
        (
            f"- {chunk.get('source_file', 'Unknown source')}, "
            f"page {chunk.get('page_number', 'Unknown page')}, "
            f"chunk {chunk.get('chunk_index', 'Unknown chunk')}"
        )
        for chunk in context_chunks
    )

    client = get_openai_client()
    response = client.chat.completions.create(
        model=AZURE_OPENAI_CHAT_DEPLOYMENT,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a due diligence AI analyst. Answer clearly, cautiously, "
                    "and concisely. When the question is about the uploaded document, "
                    "answer only from the provided context. If the provided context does "
                    "not support the answer, say that the uploaded document context does "
                    "not contain enough information. Include a short 'Sources used' "
                    "section listing only the file, page, and chunk references that "
                    "support your answer."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Use the following retrieved document context to answer the question.\n\n"
                    f"{context}\n\n"
                    "Available source references:\n"
                    f"{sources}\n\n"
                    f"Question: {question}"
                ),
            },
        ],
    )

    return response.choices[0].message.content
