from io import BytesIO
from typing import Any

from pypdf import PdfReader


def extract_text_from_uploaded_pdfs(uploaded_files: list[Any]) -> list[dict[str, Any]]:
    documents = []

    for uploaded_file in uploaded_files:
        reader = PdfReader(BytesIO(uploaded_file.getvalue()))
        page_text = []

        for page_number, page in enumerate(reader.pages, start=1):
            page_text.append(
                {
                    "page_number": page_number,
                    "text": page.extract_text() or "",
                }
            )

        text = "\n\n".join(page["text"] for page in page_text).strip()
        documents.append(
            {
                "file_name": uploaded_file.name,
                "page_count": len(reader.pages),
                "character_count": len(text),
                "text": text,
                "pages": page_text,
            }
        )

    return documents
