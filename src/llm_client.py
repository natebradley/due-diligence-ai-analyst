from openai import OpenAI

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
