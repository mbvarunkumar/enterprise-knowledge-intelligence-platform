from pathlib import Path
import glob

from docx import Document as DocxDocument
from langchain_core.documents import Document


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "raw"

def load_docx():

    docx_files = glob.glob(
        str(DATA_DIR / "**" / "*.docx"),
        recursive=True
    )

    all_documents = []

    for file_path in docx_files:

        file_path = Path(file_path)

        docx = DocxDocument(file_path)

        paragraphs = [
            paragraph.text
            for paragraph in docx.paragraphs
            if paragraph.text.strip()
        ]

        tables = []

        for table in docx.tables:

            for row in table.rows:

                row_data = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                tables.append(" | ".join(row_data))
        content = "\n".join(paragraphs + tables)

        document = Document(
            page_content=content,
            metadata={
                "source": str(file_path),
                "department": file_path.parent.name,
                "file_type": "docx"
            }
        )

        all_documents.append(document)

    return all_documents


if __name__ == "__main__":

    documents = load_docx()

    print(f"Total DOCX documents loaded: {len(documents)}")

    if documents:
        print("\nFirst document:")
        print(documents[0])
