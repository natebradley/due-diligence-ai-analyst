import streamlit as st

try:
    from src.config import (
        AZURE_OPENAI_CHAT_DEPLOYMENT,
        AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
    )
    from src.llm_client import get_openai_client

    azure_config_error = None
except Exception as exc:
    AZURE_OPENAI_CHAT_DEPLOYMENT = None
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT = None
    get_openai_client = None
    azure_config_error = exc

st.set_page_config(
    page_title="Due Diligence AI Analyst",
    page_icon="??",
    layout="wide",
)

st.title("Due Diligence AI Analyst")
st.caption("A document-grounded AI analyst for business, financial, and risk review.")

with st.sidebar:
    st.header("Project Status")
    st.success("Streamlit app is running.")
    if azure_config_error is None:
        st.success("Azure OpenAI client configured.")
        st.write(f"Chat deployment name: `{AZURE_OPENAI_CHAT_DEPLOYMENT}`")
        st.write(f"Embedding deployment name: `{AZURE_OPENAI_EMBEDDING_DEPLOYMENT}`")
    else:
        st.error("Azure OpenAI client is not configured.")
        st.caption("Check the required Azure OpenAI environment variables and restart the app.")

st.subheader("Upload Documents")

uploaded_files = st.file_uploader(
    "Upload one or more PDF documents",
    type=["pdf"],
    accept_multiple_files=True,
)

if uploaded_files:
    st.write(f"Uploaded {len(uploaded_files)} file(s):")
    for file in uploaded_files:
        st.write(f"- {file.name}")
else:
    st.write("No documents uploaded yet.")

st.subheader("Ask a Question")

question = st.chat_input("Ask something about the uploaded documents...")

if question:
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        if azure_config_error is not None or get_openai_client is None:
            st.error(
                "Azure OpenAI is not configured yet. Check the required environment variables and try again."
            )
        else:
            try:
                client = get_openai_client()
                response = client.chat.completions.create(
                    model=AZURE_OPENAI_CHAT_DEPLOYMENT,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are the assistant inside Due Diligence AI Analyst, a Streamlit app "
                                "intended to help review uploaded business, financial, legal, operational, "
                                "and risk-related documents. The long-term goal is document-grounded due "
                                "diligence analysis using retrieval-augmented generation. PDF ingestion "
                                "and retrieval are not implemented yet, so you cannot ground answers in "
                                "uploaded documents. Answer clearly, cautiously, and transparently. If the "
                                "user asks what the app does, explain that it is a due diligence assistant "
                                "that will eventually analyze uploaded PDFs; right now it can answer general "
                                "questions using Azure OpenAI, but cannot yet ground answers in uploaded "
                                "documents."
                            ),
                        },
                        {
                            "role": "user",
                            "content": (
                                "Document-grounded retrieval is not connected yet, so answer generally "
                                "and explicitly mention that limitation. User question: "
                                f"{question}"
                            ),
                        },
                    ],
                )
                st.write(response.choices[0].message.content)
            except Exception:
                st.error(
                    "Azure OpenAI request failed. Check the deployment configuration, credentials, and network access."
                )
