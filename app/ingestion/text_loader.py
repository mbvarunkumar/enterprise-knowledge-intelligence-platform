
from pathlib import Path
import glob

from langchain_core.documents import Document


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "raw"


def load_txt():

    txt_files = glob.glob(
        str(DATA_DIR / "**" / "*.txt"),
        recursive=True
    )

    all_documents = []

    for file_path in txt_files:

        file_path = Path(file_path)

        # Read text file
        content = file_path.read_text(
            encoding="utf-8"
        )

        # Create LangChain Document
        document = Document(
            page_content=content,
            metadata={
                "source": str(file_path),
                "department": file_path.parent.name,
                "file_type": "txt"
            }
        )

        all_documents.append(document)

    return all_documents


if __name__ == "__main__":

    documents = load_txt()

    print(f"Total TXT documents loaded: {len(documents)}")

    if documents:
        print("\nFirst document:")
        print(documents[0])
