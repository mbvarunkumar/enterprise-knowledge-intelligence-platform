
from app.ingestion.loader import load_all_documents

from app.ingestion.preprocessor import (
    preprocess_documents,
    chunk_documents
)

from app.embedding.embedding_model import generate_embeddings

from app.vectorstore.chroma_store import (
    store_chunks,
    create_vector_store
)


def run_ingestion():

    # 1. Load documents
    documents = load_all_documents()
    print("Documents loaded:", len(documents))

    # 2. Preprocess
    processed_documents = preprocess_documents(documents)
    print("Documents after preprocessing:", len(processed_documents))

    # 3. Generate chunks
    chunks = chunk_documents(processed_documents)
    print("Total chunks:", len(chunks))

    if not chunks:
        raise ValueError("No chunks generated.")

    # 4. Generate embeddings
    embeddings = generate_embeddings(chunks)
    print("Total embeddings:", len(embeddings))

    # 5. Validate counts
    if len(chunks) != len(embeddings):
        raise ValueError("Chunk and embedding counts do not match.")

    # 6. Validate dimensions
    if any(len(vector) != 384 for vector in embeddings):
        raise ValueError("Unexpected embedding dimensions.")

    # 7. Store in ChromaDB
    collection = store_chunks(chunks, embeddings)

    # 8. Verify storage
    total_records = collection.count()

    print("\n========== INGESTION REPORT ==========")
    print("Chunks generated:", len(chunks))
    print("Embeddings generated:", len(embeddings))
    print("Embedding dimensions:", len(embeddings[0]))
    print("ChromaDB records:", total_records)

    if total_records != len(chunks):
        raise ValueError(
            "ChromaDB record count does not match chunk count. "
            "Check for duplicate chunk IDs or stale records."
        )

    print("\nSUCCESS: All chunks stored successfully!")

    # 9. Inspect sample records
    sample = collection.get(
        limit=3,
        include=["documents", "metadatas", "embeddings"]
    )

    print("\n========== SAMPLE STORED RECORDS ==========")

    for i in range(len(sample["ids"])):
        print("\nID:", sample["ids"][i])
        print("Document:", sample["documents"][i][:100])
        print("Metadata:", sample["metadatas"][i])
        print("Vector dimensions:", len(sample["embeddings"][i]))





if __name__ == "__main__":
    run_ingestion()
