
import re

from pathlib import Path
from functools import lru_cache

from sentence_transformers import CrossEncoder

from app.retrieval.hybrid_retriever import (
    retrieve_hybrid
)

from app.security.access_control import (
    AccessContext,
    resolve_access,
    build_metadata_filter,
    validate_retrieved_documents
)


RERANKER_MODEL = (
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

DEFAULT_TOP_K = 5
DEFAULT_CANDIDATE_K = 10
BATCH_SIZE = 16


# =====================================
# Load Cross-Encoder Model
# =====================================

@lru_cache(maxsize=1)
def get_reranker_model():

    model = CrossEncoder(
        RERANKER_MODEL,
        device="cpu"
    )

    return model


# =====================================
# Metadata-Aware Reranking Context
# =====================================

def build_rerank_context(
    document: dict
) -> str:

    metadata = document.get("metadata", {})

    source = metadata.get("source", "")

    department = metadata.get(
        "department",
        "unknown"
    )

    title = Path(source).stem

    title = re.sub(
        r"^\d+[_-]*",
        "",
        title
    )

    title = (
        title.replace("_", " ")
        .replace("-", " ")
        .title()
    )

    department = (
        department.replace("_", " ").title()
    )

    context = (
        f"Document title: {title}\n"
        f"Department: {department}\n\n"
        f"Content:\n{document['content']}"
    )

    return context


# =====================================
# Secure Reranking
# =====================================

def rerank_documents(
    query: str,
    documents: list[dict],
    access_context: AccessContext,
    top_k: int = DEFAULT_TOP_K,
    score_threshold: float | None = None
) -> list[dict]:

    if not query.strip():
        raise ValueError(
            "Query cannot be empty."
        )

    if top_k <= 0:
        raise ValueError(
            "top_k must be positive."
        )

    # Reject empty authorization scope

    build_metadata_filter(access_context)

    # Validate documents before model inference

    validate_retrieved_documents(
        documents,
        access_context
    )

    if not documents:
        return []

    # Load cross-encoder model

    model = get_reranker_model()

    # Prepare query-document pairs

    pairs = [

        (
            query,
            build_rerank_context(document)
        )

        for document in documents
    ]

    # Calculate relevance scores

    scores = model.predict(
        pairs,
        batch_size=BATCH_SIZE,
        show_progress_bar=False
    )

    reranked_documents = []

    for document, score in zip(
        documents,
        scores
    ):

        result = {
            **document,
            "rerank_score": float(score)
        }

        reranked_documents.append(result)

    # Sort by relevance score

    reranked_documents.sort(
        key=lambda document: document["rerank_score"],
        reverse=True
    )

    # Apply relevance threshold

    if score_threshold is not None:

        reranked_documents = [

            document

            for document in reranked_documents

            if document["rerank_score"] >= score_threshold
        ]

    # Select final documents

    final_results = reranked_documents[:top_k]

    # Final authorization validation

    validate_retrieved_documents(
        final_results,
        access_context
    )

    return final_results


# =====================================
# Secure Retrieval + Reranking
# =====================================

def retrieve_and_rerank(
    query: str,
    access_context: AccessContext,
    top_k: int = DEFAULT_TOP_K,
    candidate_k: int = DEFAULT_CANDIDATE_K,
    score_threshold: float | None = None
) -> list[dict]:

    if not query.strip():
        raise ValueError(
            "Query cannot be empty."
        )

    if top_k <= 0:
        raise ValueError(
            "top_k must be positive."
        )

    if candidate_k <= 0:
        raise ValueError(
            "candidate_k must be positive."
        )

    build_metadata_filter(access_context)

    # Retrieve authorized hybrid candidates

    hybrid_results = retrieve_hybrid(
        query=query,
        access_context=access_context,
        top_k=candidate_k * 2,
        candidate_k=candidate_k
    )

    # Rerank authorized candidates

    final_results = rerank_documents(
        query=query,
        documents=hybrid_results,
        access_context=access_context,
        top_k=top_k,
        score_threshold=score_threshold
    )

    return final_results


# =====================================
# Test Secure Reranking
# =====================================

if __name__ == "__main__":

    score_threshold = -1.0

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

            results = retrieve_and_rerank(
                query=query,
                access_context=access,
                top_k=5,
                candidate_k=10,
                score_threshold=score_threshold
            )

            print(
                "Score threshold:",
                score_threshold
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
                    "RRF score:",
                    document["rrf_score"]
                )

                print(
                    "Rerank score:",
                    document["rerank_score"]
                )

            if not results:

                print(
                    "No sufficiently relevant "
                    "authorized documents found."
                )

            print("\nAuthorization validation: PASSED")

        except PermissionError as error:

            print("Access denied:", error)

    # Direct unauthorized document test

    print("\n========== RERANKER SECURITY TEST ==========")

    access = resolve_access("employee_001")

    unauthorized_document = {
        "id": "test_finance_001",
        "content": "Confidential finance policy.",
        "metadata": {
            "department": "finance"
        }
    }

    try:

        rerank_documents(
            query="What is the finance policy?",
            documents=[unauthorized_document],
            access_context=access
        )

    except PermissionError as error:

        print("Security check passed:", error)

    else:

        raise AssertionError(
            "Unauthorized document was not rejected."
        )
