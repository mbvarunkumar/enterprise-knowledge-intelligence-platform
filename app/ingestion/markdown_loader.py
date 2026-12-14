
from pathlib import Path
import glob

from langchain_core.documents import Document


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "raw"


def load_markdown():

    # Discover Markdown files recursively
    markdown_files = glob.glob(
        str(DATA_DIR / "**" / "*.md"),
        recursive=True
    )

    all_documents = []

    for file_path in markdown_files:

        file_path = Path(file_path)


        if file_path.name.lower() == "readme.md":
            continue

        # Read Markdown content
        content = file_path.read_text(
            encoding="utf-8"
        )

        # Create LangChain Document
        document = Document(
            page_content=content,
            metadata={
                "source": str(file_path),
                "department": file_path.parent.name,
                "file_type": "markdown"
            }
        )

        all_documents.append(document)

    return all_documents


if __name__ == "__main__":

    documents = load_markdown()

    print(f"Total Markdown documents loaded: {len(documents)}")

    if documents:
        print("\nFirst document:")
        print(documents[0])
