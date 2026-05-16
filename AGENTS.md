# Due Diligence AI Analyst

## Project Purpose

Due Diligence AI Analyst is a local VS Code Python project for building a due diligence analysis assistant. The app is a Streamlit + Azure OpenAI + RAG + lightweight agents project.

The project will eventually support PDF ingestion, document chunking, Azure OpenAI embeddings, Chroma vector storage, retrieval-augmented generation, and simple agent classes for focused analysis workflows.

## Working Rules for Codex

1. Use Python 3.11 and the existing `.venv` virtual environment.
2. Prefer small, incremental changes.
3. Do not inspect, print, modify, summarize, or expose the real `.env` file.
4. Use `.env.example` only for environment-variable documentation.
5. Never hard-code API keys, endpoints, or secrets.
6. After making changes, summarize exactly which files changed.
7. Do not run destructive commands.
8. Keep the app runnable with:

   ```bash
   python -m streamlit run app.py
   ```

