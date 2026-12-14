
import re

from rank_bm25 import BM25Okapi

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
# Tokenization
# =====================================

def tokenize(text: str) -> list[str]:

    return re.findall(
        r"\b\w+\b",
        text.lower()
    )


# =====================================
# Secure BM25 Retrieval
# =====================================

def retrieve_bm25(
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

    # Retrieve only authorized documents

    records = collection.get(
        where=metadata_filter,
        include=[
            "documents",
            "metadatas"
        ]
    )

    ids = records["ids"]

    documents = records["documents"]

    metadatas = records["metadatas"]

    if not documents:
        return []

    # Prepare authorized corpus

    authorized_documents = []

    for index in range(len(ids)):

        document = {
            "id": ids[index],
            "content": documents[index],
            "metadata": metadatas[index]
        }

        authorized_documents.append(document)

    # Validate corpus before BM25 indexing

    validate_retrieved_documents(
        authorized_documents,
        access_context
    )

    # Tokenize documents

    tokenized_corpus = [
        tokenize(document)
        for document in documents
    ]

    if not any(tokenized_corpus):
        return []

    # Create BM25 index

    bm25 = BM25Okapi(tokenized_corpus)

    # Tokenize query

    tokenized_query = tokenize(query)

    if not tokenized_query:
        return []

    # Calculate BM25 scores

    scores = bm25.get_scores(
        tokenized_query
    )

    # Rank documents

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    # Prepare retrieval results

    retrieved_documents = []

    query_tokens = set(tokenized_query)

    for index in ranked_indices:

        # Skip documents without keyword overlap

        if not query_tokens.intersection(
            tokenized_corpus[index]
        ):
            continue

        document = {
            **authorized_documents[index],

            "bm25_score": float(
                scores[index]
            )
        }

        retrieved_documents.append(document)

        if len(retrieved_documents) == top_k:
            break

    # Final authorization validation

    validate_retrieved_documents(
        retrieved_documents,
        access_context
    )

    return retrieved_documents


# =====================================
# Test Secure BM25 Retrieval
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

            results = retrieve_bm25(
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
                    "BM25 score:",
                    document["bm25_score"]
                )

            print("\nAuthorization validation: PASSED")

        except PermissionError as error:

            print("Access denied:", error)
