import streamlit as st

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
    st.info("Next: connect Azure OpenAI.")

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
        st.write(
            "This is a placeholder response. Soon, I will answer using retrieved document chunks and Azure OpenAI."
        )
