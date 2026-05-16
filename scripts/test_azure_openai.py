from src.llm_client import test_chat_completion, test_embedding


def main() -> None:
    print('Testing Azure OpenAI chat completion...')
    chat_result = test_chat_completion()
    print('Chat result:')
    print(chat_result)

    print()
    print('Testing Azure OpenAI embedding...')
    embedding_length = test_embedding()
    print(f'Embedding vector length: {embedding_length}')

    print()
    print('Azure OpenAI connection test completed successfully.')


if __name__ == '__main__':
    main()
