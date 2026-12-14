
from app.ingestion.pdf_loader import load_pdfs
from app.ingestion.docx_loader import load_docx
from app.ingestion.text_loader import load_txt
from app.ingestion.markdown_loader import load_markdown


def load_all_documents():

    all_documents = []

    # Load PDF documents
    pdf_documents = load_pdfs()
    all_documents.extend(pdf_documents)

    # Load DOCX documents
    docx_documents = load_docx()
    all_documents.extend(docx_documents)

    # Load TXT documents
    txt_documents = load_txt()
    all_documents.extend(txt_documents)

    # Load Markdown documents
    markdown_documents = load_markdown()
    all_documents.extend(markdown_documents)

    return all_documents


if __name__ == "__main__":

    documents = load_all_documents()

    print(f"Total documents loaded: {len(documents)}")

    # Count documents by file type
    file_types = {}

    for document in documents:

        file_type = document.metadata["file_type"]

        file_types[file_type] = file_types.get(file_type, 0) + 1

    print("\nDocuments by file type:")

    for file_type, count in file_types.items():
        print(f"{file_type}: {count}")
