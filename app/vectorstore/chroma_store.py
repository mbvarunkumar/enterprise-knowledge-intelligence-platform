import hashlib
from pathlib import Path
from langchain_core.documents import Document
import chromadb


# =====================================
# Configuration
# =====================================

BASE_DIR = Path(__file__).resolve().parents[2]

CHROMA_DB_PATH = BASE_DIR / "data" / "vector_store" / "chroma_db"

COLLECTION_NAME = "technova_documents"


# =====================================
# Create / Connect to Vector Store
# =====================================

def create_vector_store():

    CHROMA_DB_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    client = chromadb.PersistentClient(
        path=str(CHROMA_DB_PATH)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return collection




def store_chunks(chunks, embeddings):

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match."
        )

    if not chunks:
        raise ValueError("No chunks provided.")

    collection = create_vector_store()

    texts = []
    metadatas = []
    ids = []

    for chunk in chunks:

        text = chunk.page_content

        metadata = {
            key: value
            for key, value in chunk.metadata.items()
            if isinstance(value, (str, int, float, bool))
        }

        source = str(metadata.get("source", "unknown"))

        unique_content = f"{source}:{text}"

        chunk_id = hashlib.sha256(
            unique_content.encode("utf-8")
        ).hexdigest()

        texts.append(text)
        metadatas.append(metadata)
        ids.append(chunk_id)

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return collection



# =====================================
# Get Existing Vector Store
# =====================================

def get_vector_store():

    return create_vector_store()


# =====================================
# Get Retriever
# =====================================

def get_retriever(
    embedding_function,
    k=3
):

    collection = create_vector_store()

    return collection

if __name__ == "__main__":
    pass