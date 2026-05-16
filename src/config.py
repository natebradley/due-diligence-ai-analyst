import os
from dotenv import load_dotenv

load_dotenv()


def get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f'Missing required environment variable: {name}')
    return value


def build_azure_openai_base_url(endpoint: str) -> str:
    endpoint = endpoint.rstrip('/')

    if endpoint.endswith('/openai/v1'):
        return endpoint + '/'

    return endpoint + '/openai/v1/'


AZURE_OPENAI_ENDPOINT = get_required_env('AZURE_OPENAI_ENDPOINT')
AZURE_OPENAI_API_KEY = get_required_env('AZURE_OPENAI_API_KEY')
AZURE_OPENAI_CHAT_DEPLOYMENT = get_required_env('AZURE_OPENAI_CHAT_DEPLOYMENT')
AZURE_OPENAI_EMBEDDING_DEPLOYMENT = get_required_env('AZURE_OPENAI_EMBEDDING_DEPLOYMENT')

AZURE_OPENAI_BASE_URL = build_azure_openai_base_url(AZURE_OPENAI_ENDPOINT)
