from pathlib import Path
import glob
from pypdf import PdfReader
from langchain_core.documents import Document

parent_root=Path(__file__).resolve().parents[2]
#print(parent_root)
DATA_DIR=parent_root/"data"/"raw"

all_documents=[]

def load_pdfs():
    pdf_files=glob.glob(str((DATA_DIR)/"**"/"*.pdf"),recursive=True)
    for pdf_file in pdf_files:
        pdf_path=Path(pdf_file)
        reader=PdfReader(pdf_path)
        total_pages=len(reader.pages)
        for page_number,page in enumerate(reader.pages):
            text=page.extract_text() or ""
            document = Document(
                page_content=text,
                metadata={
                    "source": str(pdf_path),
                    "department": pdf_path.parent.name,
                    "page": page_number,
                    "file_type": "pdf",
                    "page_label": str(page_number + 1),
                    "total_pages": total_pages
                }
            )

            all_documents.append(document)

    return all_documents

if __name__ == "__main__":

    documents = load_pdfs()

    print(f"Total pages loaded: {len(documents)}")

    if documents:
        print("\nFirst document:")
        print(documents[0])
