# Deployment Notes

This project is prepared to run as a Dockerized Streamlit app on port `7860`, which is compatible with Hugging Face Spaces Docker deployment.

## Build Locally

```bash
docker build -t due-diligence-ai-analyst .
```

## Run Locally

Provide Azure OpenAI settings as environment variables. Do not commit secrets to Git.

```bash
docker run --rm -p 7860:7860 \
  -e AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com" \
  -e AZURE_OPENAI_API_KEY="your-api-key" \
  -e AZURE_OPENAI_CHAT_DEPLOYMENT="your-chat-deployment" \
  -e AZURE_OPENAI_EMBEDDING_DEPLOYMENT="your-embedding-deployment" \
  due-diligence-ai-analyst
```

Then open:

```text
http://localhost:7860
```

## Required Environment Variables

- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_CHAT_DEPLOYMENT`
- `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`

## Hugging Face Spaces

To deploy on Hugging Face Spaces:

1. Create a new Hugging Face Space.
2. Choose Docker as the SDK.
3. Add these Space secrets/settings:
   - `AZURE_OPENAI_ENDPOINT`
   - `AZURE_OPENAI_API_KEY`
   - `AZURE_OPENAI_CHAT_DEPLOYMENT`
   - `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`
4. Add the Hugging Face Space Git remote locally.
5. Push the repository to the Hugging Face Space remote.

The local `.env` file is for local development only. Do not commit `.env`, API keys, endpoints, or other secrets.

Streamlit file uploads on Hugging Face Spaces run through the Space proxy. Keep `.streamlit/config.toml` in the repository so the container starts with proxy-friendly Streamlit settings for uploads.
