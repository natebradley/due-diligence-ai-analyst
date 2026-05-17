---
title: Due Diligence AI Analyst
emoji: 📄
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
short_description: PDF due diligence analyst
---

# Due Diligence AI Analyst

Due Diligence AI Analyst is a document-grounded due diligence assistant built with Streamlit, Azure OpenAI, ChromaDB, and retrieval-augmented generation (RAG).

The app lets a user upload PDF documents, ask questions about those documents, and generate a due diligence memo grounded in retrieved document context. It is designed as a practical end-to-end AI application workflow that can run locally, in Docker, and on Hugging Face Spaces.

## Project Purpose

This project demonstrates an end-to-end AI app workflow using:

- Streamlit for the user interface
- Azure OpenAI for chat completions and embeddings
- PDF text extraction and chunking
- ChromaDB for local vector storage
- Retrieval-augmented generation for grounded answers and memo drafting
- Docker for reproducible deployment
- Hugging Face Spaces for hosted deployment readiness

This is a portfolio-style learning project. It is not legal, financial, accounting, investment, or professional due diligence advice.

## Features

- PDF upload
- PDF text extraction
- Text chunking
- Azure OpenAI embeddings
- Local Chroma vector store
- Retrieval-augmented generation
- Question answering over uploaded documents
- Document-grounded due diligence memo generation
- Markdown memo download
- Dockerized deployment
- Hugging Face Spaces deployment readiness

## Architecture / How It Works

At a high level, the app turns uploaded PDFs into searchable document context, then uses retrieved context to answer questions or draft a memo.

```text
User uploads PDFs
        |
        v
App extracts PDF text
        |
        v
Text is split into chunks
        |
        v
Chunks are embedded with Azure OpenAI
        |
        v
Embeddings and chunk metadata are stored in Chroma
        |
        v
Relevant chunks are retrieved for a question or memo section
        |
        v
Azure OpenAI generates an answer or memo using retrieved context
```

The generated output should be understood as a document-grounded draft. Users should verify important claims against the original PDFs.

## Tools Used

- **Python**: Core application language.
- **Streamlit**: Web app framework for the upload, Q&A, and memo interface.
- **Azure OpenAI**: Provides chat completions for answers and memo generation.
- **Embedding model**: Converts text chunks into vectors for semantic search.
- **ChromaDB**: Local vector database used to store and retrieve embedded document chunks.
- **Docker**: Packages the app and dependencies into a reproducible container.
- **Hugging Face Spaces**: Hosts the Dockerized Streamlit app on port `7860`.
- **Git/GitHub**: Tracks source code, documentation, configuration templates, and deployment files.

## Local Setup

The project is intended to run with Python 3.11.

Create and activate a virtual environment in Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create a local `.env` file based on `.env.example`:

```powershell
Copy-Item .env.example .env
```

Edit `.env` locally with your own Azure OpenAI values. Do not commit `.env`.

Run the app locally:

```powershell
python -m streamlit run app.py
```

## Required Environment Variables

The app requires these environment variables:

- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_CHAT_DEPLOYMENT`
- `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`

Do not hard-code these values in source code or documentation.

## Docker Usage

Docker packages the app and its dependencies into a reproducible container.

Build the image:

```bash
docker build -t due-diligence-ai-analyst .
```

Run the container with local environment variables from `.env`:

```bash
docker run --rm --env-file .env -p 7860:7860 due-diligence-ai-analyst
```

Then open:

```text
http://localhost:7860
```

## Hugging Face Spaces Deployment

This project is prepared for Hugging Face Spaces using the Docker SDK and app port `7860`. The YAML metadata block at the top of this README is used by Hugging Face Spaces and should remain valid YAML front matter.

For a hosted Space, configure secrets in the Hugging Face Space settings rather than committing them to Git:

- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_CHAT_DEPLOYMENT`
- `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`

Uploaded documents and Chroma data are runtime/local artifacts. The directories `data/uploads` and `data/chroma`, any `chroma.sqlite3` database files, and generated memo files are not meant to be tracked in Git.

## Repository Hygiene / Security Notes

Do not commit:

- `.env`
- Uploaded PDFs or other uploaded documents
- `data/uploads`
- `data/chroma`
- `chroma.sqlite3`
- Generated memo files
- Local runtime artifacts and caches

Only source code, configuration templates, documentation, and deployment files should be committed.

This app processes user-uploaded documents. Avoid uploading sensitive, confidential, privileged, or regulated documents to public or shared deployments unless you understand the data handling and access risks.

## Limitations and Future Improvements

- Better citation UX
- More robust document parsing
- Better source traceability
- Authentication and user isolation
- Persistent cloud storage
- Larger document handling
- More agentic workflows
- Evaluation and testing of memo quality

## Disclaimer

This app is for educational and demonstration purposes only. It does not provide legal, financial, accounting, investment, or professional due diligence advice.

Users should verify outputs against the original documents before relying on them.
