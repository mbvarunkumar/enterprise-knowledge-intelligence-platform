from functools import lru_cache
from langchain_huggingface import HuggingFaceEmbeddings


EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


# Initialize and cache the embedding model
@lru_cache(maxsize=1)
def get_embedding_model():

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,

        model_kwargs={
            "device": "cpu"
        },

        encode_kwargs={
            "normalize_embeddings": True
        }
    )

    return embeddings


# Generate embeddings for document chunks
def generate_embeddings(chunks):

    embedding_model = get_embedding_model()

    texts = [
        chunk.page_content
        for chunk in chunks
    ]

    vectors = embedding_model.embed_documents(texts)

    return vectors


# Generate embedding for a user query
def generate_query_embedding(query: str) -> list[float]:

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    embedding_model = get_embedding_model()

    query_embedding = embedding_model.embed_query(query)

    return query_embedding


# Test query embedding
if __name__ == "__main__":

    query = "What is the testing strategy?"

    vector = generate_query_embedding(query)

    print("Query:", query)

    print("Vector dimensions:", len(vector))

    print("First 10 values:", vector[:10])