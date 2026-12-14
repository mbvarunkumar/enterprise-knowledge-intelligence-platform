
from app.retrieval.retriever import (
    retrieve_documents
)

from app.retrieval.bm25_retriever import (
    retrieve_bm25
)

from app.security.access_control import (
    AccessContext,
    resolve_access,
    build_metadata_filter,
    validate_retrieved_documents
)


RRF_K = 60


# =====================================
# Reciprocal Rank Fusion
# =====================================

def reciprocal_rank_fusion(
    semantic_results,
    bm25_results,
    k: int = RRF_K
):

    if k <= 0:
        raise ValueError(
            "RRF k must be positive."
        )

    fused_documents = {}

    for retrieval_type, results in [

        ("semantic", semantic_results),

        ("bm25", bm25_results)

    ]:

        for rank, document in enumerate(
            results,
            start=1
        ):

            document_id = document["id"]

            if document_id not in fused_documents:

                fused_documents[document_id] = {

                    "id": document_id,

                    "content": document["content"],

                    "metadata": document["metadata"],

                    "semantic_rank": None,

                    "bm25_rank": None,

                    "distance": None,

                    "bm25_score": None,

                    "rrf_score": 0.0
                }

            rrf_score = 1 / (k + rank)

            fused_documents[document_id][
                "rrf_score"
            ] += rrf_score

            if retrieval_type == "semantic":

                fused_documents[document_id][
                    "semantic_rank"
                ] = rank

                fused_documents[document_id][
                    "distance"
                ] = document["distance"]

            else:

                fused_documents[document_id][
                    "bm25_rank"
                ] = rank

                fused_documents[document_id][
                    "bm25_score"
                ] = document["bm25_score"]

    ranked_documents = sorted(

        fused_documents.values(),

        key=lambda document: document["rrf_score"],

        reverse=True
    )

    return ranked_documents


# =====================================
# Secure Hybrid Retrieval
# =====================================

def retrieve_hybrid(
    query: str,
    access_context: AccessContext,
    top_k: int = 5,
    candidate_k: int = 10
) -> list[dict]:

    # Validate inputs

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

    # Reject empty authorization scope

    build_metadata_filter(access_context)

    # Secure semantic retrieval

    semantic_results = retrieve_documents(
        query=query,
        access_context=access_context,
        top_k=candidate_k
    )

    # Secure BM25 retrieval

    bm25_results = retrieve_bm25(
        query=query,
        access_context=access_context,
        top_k=candidate_k
    )

    # Validate both retrieval branches

    validate_retrieved_documents(
        semantic_results,
        access_context
    )

    validate_retrieved_documents(
        bm25_results,
        access_context
    )

    # Merge results using RRF

    fused_results = reciprocal_rank_fusion(
        semantic_results,
        bm25_results
    )

    # Validate fused results

    validate_retrieved_documents(
        fused_results,
        access_context
    )

    return fused_results[:top_k]


# =====================================
# Test Secure Hybrid Retrieval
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

            results = retrieve_hybrid(
                query=query,
                access_context=access,
                top_k=5,
                candidate_k=10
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
                    "Semantic rank:",
                    document["semantic_rank"]
                )

                print(
                    "BM25 rank:",
                    document["bm25_rank"]
                )

                print(
                    "RRF score:",
                    document["rrf_score"]
                )

            print("\nAuthorization validation: PASSED")

        except PermissionError as error:

            print("Access denied:", error)
