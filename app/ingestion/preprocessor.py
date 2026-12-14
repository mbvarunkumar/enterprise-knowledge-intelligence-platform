from langchain_text_splitters import RecursiveCharacterTextSplitter

def clean_text(documents):

    for doc in documents:

        doc.page_content = " ".join(doc.page_content.split())

    return documents

def remove_empty_documents(documents):

    cleaned_documents = []

    for doc in documents:

        if doc.page_content.strip():
            cleaned_documents.append(doc)

    return cleaned_documents


def validate_metadata(documents):

    required_fields = ["source", "department", "file_type"]

    for doc in documents:

        for field in required_fields:

            if field not in doc.metadata:
                raise ValueError(
                    f"Missing metadata: {field} "
                    f"in document: {doc.metadata.get('source', 'Unknown')}"
                )

    return documents


def preprocess_documents(documents):

    documents = clean_text(documents)

    documents = remove_empty_documents(documents)

    documents = validate_metadata(documents)

    return documents

def chunk_documents(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    return chunks

if __name__ == "__main__":

    from app.ingestion.loader import load_all_documents

    documents = load_all_documents()

    processed_documents = preprocess_documents(documents)

    print(f"Total documents after preprocessing: {len(processed_documents)}")

    chunks = chunk_documents(processed_documents)

    print("Total documents:", len(processed_documents))
    print("Total chunks:", len(chunks))

    print("\nFirst chunk:")
    print(chunks[0].page_content)

    print("\nFirst chunk metadata:")
    print(chunks[0].metadata)