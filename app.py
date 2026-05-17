import streamlit as st

from src.pdf_loader import extract_text_from_uploaded_pdfs
from src.text_chunker import chunk_text

try:
    from src.config import (
        AZURE_OPENAI_CHAT_DEPLOYMENT,
        AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
    )
    from src.llm_client import answer_with_context, generate_due_diligence_memo

    azure_config_error = None
except Exception:
    AZURE_OPENAI_CHAT_DEPLOYMENT = None
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT = None
    answer_with_context = None
    generate_due_diligence_memo = None
    azure_config_error = True

try:
    from src.vector_store import (
        build_vector_store,
        retrieve_memo_section_context,
        retrieve_relevant_chunks,
    )

    rag_config_error = None
except Exception:
    build_vector_store = None
    retrieve_memo_section_context = None
    retrieve_relevant_chunks = None
    rag_config_error = True

st.set_page_config(
    page_title="Due Diligence AI Analyst",
    page_icon="??",
    layout="wide",
)

st.title("Due Diligence AI Analyst")
st.caption("A document-grounded AI analyst for business, financial, and risk review.")

if "extracted_documents" not in st.session_state:
    st.session_state.extracted_documents = []

if "uploaded_file_signature" not in st.session_state:
    st.session_state.uploaded_file_signature = None

if "document_chunks" not in st.session_state:
    st.session_state.document_chunks = []

if "vector_store_ready" not in st.session_state:
    st.session_state.vector_store_ready = False

if "generated_memo" not in st.session_state:
    st.session_state.generated_memo = None

if "memo_context_by_section" not in st.session_state:
    st.session_state.memo_context_by_section = {}

if "memo_download_filename" not in st.session_state:
    st.session_state.memo_download_filename = "due_diligence_memo.md"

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
    if rag_config_error is None:
        st.success("Local RAG vector store available.")
    else:
        st.warning("Local RAG vector store is not available yet.")

st.subheader("Upload Documents")

uploaded_files = st.file_uploader(
    "Upload one or more PDF documents",
    type=["pdf"],
    accept_multiple_files=True,
)

if uploaded_files:
    st.write(f"Uploaded {len(uploaded_files)} file(s):")
    uploaded_file_signature = tuple((file.name, file.size) for file in uploaded_files)

    if uploaded_file_signature != st.session_state.uploaded_file_signature:
        try:
            st.session_state.extracted_documents = extract_text_from_uploaded_pdfs(
                uploaded_files
            )
            st.session_state.document_chunks = []
            chunk_index = 1
            for document in st.session_state.extracted_documents:
                for page in document.get("pages", []):
                    for chunk in chunk_text(page["text"]):
                        st.session_state.document_chunks.append(
                            {
                                "text": chunk,
                                "source_file": document["file_name"],
                                "page_number": page["page_number"],
                                "chunk_index": chunk_index,
                            }
                        )
                        chunk_index += 1

            if (
                st.session_state.document_chunks
                and rag_config_error is None
                and build_vector_store is not None
            ):
                build_vector_store(st.session_state.document_chunks)
                st.session_state.vector_store_ready = True
            else:
                st.session_state.vector_store_ready = False

            st.session_state.uploaded_file_signature = uploaded_file_signature
            st.session_state.generated_memo = None
            st.session_state.memo_context_by_section = {}
            if len(st.session_state.extracted_documents) == 1:
                source_name = st.session_state.extracted_documents[0]["file_name"]
                source_stem = source_name.rsplit(".", 1)[0]
                safe_stem = "".join(
                    character if character.isalnum() else "_"
                    for character in source_stem.lower()
                ).strip("_")
                st.session_state.memo_download_filename = (
                    f"{safe_stem}_due_diligence_memo.md"
                    if safe_stem
                    else "due_diligence_memo.md"
                )
            else:
                st.session_state.memo_download_filename = "due_diligence_memo.md"
        except Exception:
            st.session_state.extracted_documents = []
            st.session_state.document_chunks = []
            st.session_state.vector_store_ready = False
            st.session_state.generated_memo = None
            st.session_state.memo_context_by_section = {}
            st.error(
                "PDF processing failed. Check that the uploaded files are readable PDFs and that Azure OpenAI and Chroma are configured."
            )

    for document in st.session_state.extracted_documents:
        st.write(f"- {document['file_name']}")
        st.write(f"  - Pages: {document['page_count']}")
        st.write(f"  - Extracted characters: {document['character_count']}")

        preview = document["text"][:1000]
        if not preview:
            preview = "No extractable text found in this PDF."

        with st.expander(f"Preview: {document['file_name']}"):
            st.write(preview)
else:
    st.session_state.extracted_documents = []
    st.session_state.uploaded_file_signature = None
    st.session_state.document_chunks = []
    st.session_state.vector_store_ready = False
    st.session_state.generated_memo = None
    st.session_state.memo_context_by_section = {}
    st.session_state.memo_download_filename = "due_diligence_memo.md"
    st.write("No documents uploaded yet.")

st.subheader("Ask a Question")

question = st.chat_input("Ask something about the uploaded documents...")

if question:
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        if not st.session_state.extracted_documents:
            st.warning("Please upload a PDF first so I can answer from document context.")
        elif (
            azure_config_error is not None
            or answer_with_context is None
            or retrieve_relevant_chunks is None
            or rag_config_error is not None
        ):
            st.error(
                "Document-grounded answering is not configured yet. Check Azure OpenAI and Chroma setup, then try again."
            )
        elif not st.session_state.vector_store_ready:
            st.warning(
                "I could not find extractable document text to search. Try another PDF with selectable text."
            )
        else:
            try:
                relevant_chunks = retrieve_relevant_chunks(question)
                if not relevant_chunks:
                    st.warning(
                        "I could not find supporting text in the uploaded document for that question."
                    )
                else:
                    answer = answer_with_context(question, relevant_chunks)
                    st.write(answer)

                    with st.expander("Retrieved context"):
                        for index, chunk in enumerate(relevant_chunks, start=1):
                            source_file = chunk.get("source_file", "Unknown source")
                            page_number = chunk.get("page_number", "Unknown page")
                            chunk_index = chunk.get("chunk_index", "Unknown chunk")
                            distance = chunk.get("distance")
                            distance_text = (
                                f"{distance:.4f}" if isinstance(distance, float) else "N/A"
                            )

                            st.markdown(
                                f"**Result {index}: {source_file} | page {page_number} | "
                                f"chunk {chunk_index} | distance {distance_text}**"
                            )
                            st.write(chunk.get("text", ""))
            except Exception:
                st.error(
                    "Document-grounded answering failed. Check the Azure OpenAI deployment, Chroma setup, and uploaded document text."
                )

st.subheader("Generate Due Diligence Memo")

if st.button("Generate memo from uploaded documents"):
    if not st.session_state.extracted_documents:
        st.warning("Please upload a PDF first so I can generate a document-grounded memo.")
    elif (
        azure_config_error is not None
        or generate_due_diligence_memo is None
        or retrieve_memo_section_context is None
        or retrieve_relevant_chunks is None
        or rag_config_error is not None
    ):
        st.error(
            "Memo generation is not configured yet. Check Azure OpenAI and Chroma setup, then try again."
        )
    elif not st.session_state.vector_store_ready:
        st.warning(
            "I could not find extractable document text to use for a memo. Try another PDF with selectable text."
        )
    else:
        try:
            memo_context_by_section = retrieve_memo_section_context(top_k_per_section=4)
            has_memo_context = any(memo_context_by_section.values())

            if not has_memo_context:
                st.warning(
                    "I could not find enough supporting text in the uploaded document to generate a memo."
                )
            else:
                memo = generate_due_diligence_memo(memo_context_by_section)
                st.session_state.generated_memo = memo
                st.session_state.memo_context_by_section = memo_context_by_section
        except Exception:
            st.error(
                "Memo generation failed. Check the Azure OpenAI deployment, Chroma setup, and uploaded document text."
            )

if st.session_state.generated_memo:
    st.markdown("**Document-grounded due diligence memo**")
    st.write(st.session_state.generated_memo)
    st.download_button(
        "Download memo as Markdown",
        data=st.session_state.generated_memo,
        file_name=st.session_state.memo_download_filename,
        mime="text/markdown",
    )

    with st.expander("Memo evidence by section"):
        for section, chunks in st.session_state.memo_context_by_section.items():
            st.markdown(f"### {section.title()}")

            if not chunks:
                st.write("No chunks retrieved for this section.")
                continue

            for index, chunk in enumerate(chunks, start=1):
                source_file = chunk.get("source_file", "Unknown source")
                page_number = chunk.get("page_number", "Unknown page")
                chunk_index = chunk.get("chunk_index", "Unknown chunk")
                distance = chunk.get("distance")
                distance_text = f"{distance:.4f}" if isinstance(distance, float) else "N/A"

                st.markdown(
                    f"**Result {index}: {source_file} | page {page_number} | "
                    f"chunk {chunk_index} | distance {distance_text}**"
                )
                st.write(chunk.get("text", ""))
