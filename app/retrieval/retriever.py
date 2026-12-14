
from app.embedding.embedding_model import (
    generate_query_embedding
)

from app.vectorstore.chroma_store import (
    get_vector_store
)

from app.security.access_control import (
    AccessContext,
    resolve_access,
    build_metadata_filter,
    validate_retrieved_documents
)


# =====================================
# Secure Semantic Retrieval
# =====================================

def retrieve_documents(
    query: str,
    access_context: AccessContext,
    top_k: int = 5
) -> list[dict]:

    # Validate inputs

    if not query.strip():
        raise ValueError(
            "Query cannot be empty."
        )

    if top_k <= 0:
        raise ValueError(
            "top_k must be greater than zero."
        )

    # Build authorized metadata filter

    metadata_filter = build_metadata_filter(
        access_context
    )

    # Connect to ChromaDB

    collection = get_vector_store()

    if collection.count() == 0:
        return []

    # Generate query embedding

    query_embedding = generate_query_embedding(
        query
    )

    # Perform authorized semantic search

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=metadata_filter,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    # Format retrieval results

    retrieved_documents = []

    for index in range(len(results["ids"][0])):

        document = {

            "id": results["ids"][0][index],

            "content": results["documents"][0][index],

            "metadata": results["metadatas"][0][index],

            "distance": results["distances"][0][index]
        }

        retrieved_documents.append(document)

    # Defense-in-depth authorization check

    validate_retrieved_documents(
        retrieved_documents,
        access_context
    )

    return retrieved_documents


# =====================================
# Test Secure Retrieval
# =====================================

if __name__ == "__main__":

    test_cases = [

        (
            "employee_001",
            "What is the testing strategy?",
            None
        ),

        (
            "employee_001",
            "What is the revenue recognition policy?",
            None
        ),

        (
            "employee_002",
            "What is the revenue recognition policy?",
            None
        ),

        (
            "employee_005",
            "What is the backup and recovery policy?",
            None
        ),

        (
            "employee_001",
            "What is the revenue recognition policy?",
            "finance"
        ),

        (
            "admin_001",
            "What is the revenue recognition policy?",
            None
        )
    ]

    for user_id, query, department in test_cases:

        print("\n" + "=" * 60)

        print("User ID:", user_id)
        print("Query:", query)
        print("Requested department:", department)

        try:

            access = resolve_access(
                user_id=user_id,
                requested_department=department
            )

            print(
                "Allowed departments:",
                sorted(access.allowed_departments)
            )

            results = retrieve_documents(
                query=query,
                access_context=access,
                top_k=5
            )

            print(
                "Retrieved documents:",
                len(results)
            )

            for index, document in enumerate(
                results,
                start=1
            ):

                print(f"\nResult {index}")

                print(
                    "Department:",
                    document["metadata"]["department"]
                )

                print(
                    "Source:",
                    document["metadata"]["source"]
                )

                print(
                    "Cosine distance:",
                    document["distance"]
                )

            print("\nAuthorization validation: PASSED")

        except PermissionError as error:

            print("Access denied:", error)
