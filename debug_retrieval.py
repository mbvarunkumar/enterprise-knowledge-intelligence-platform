
from pathlib import Path

from app.retrieval.retriever import retrieve_documents
from app.retrieval.bm25_retriever import retrieve_bm25
from app.retrieval.hybrid_retriever import retrieve_hybrid
from app.retrieval.reranker import retrieve_and_rerank


query = "What is the minimum test coverage target?"


def print_results(title, results):

    print("\n" + "=" * 60)

    print(title)

    print("Total results:", len(results))

    for rank, document in enumerate(results, start=1):

        metadata = document["metadata"]

        filename = Path(
            metadata.get("source", "unknown")
        ).name

        print(f"\nRank: {rank}")

        print("Source:", filename)

        print("Department:", metadata.get("department"))

        print("Cosine Distance:", document.get("distance"))

        print("BM25 Score:", document.get("bm25_score"))

        print("RRF Score:", document.get("rrf_score"))

        print("Rerank Score:", document.get("rerank_score"))

        print(
            "Contains coverage:",
            "coverage" in document["content"].lower()
        )

        print("Content:", document["content"])

        print("-" * 60)


# Test 1: Semantic retrieval

semantic_results = retrieve_documents(
    query=query,
    top_k=10
)

print_results(
    "SEMANTIC RETRIEVAL",
    semantic_results
)


# Test 2: BM25 retrieval

bm25_results = retrieve_bm25(
    query=query,
    top_k=10
)

print_results(
    "BM25 RETRIEVAL",
    bm25_results
)


# Test 3: Hybrid retrieval

hybrid_results = retrieve_hybrid(
    query=query,
    top_k=20,
    candidate_k=10
)

print_results(
    "HYBRID RETRIEVAL",
    hybrid_results
)


# Test 4: Reranking without threshold

reranked_results = retrieve_and_rerank(
    query=query,
    top_k=20,
    candidate_k=10,
    score_threshold=None
)

print_results(
    "RERANKING WITHOUT THRESHOLD",
    reranked_results
)


# Test 5: Reranking with threshold

filtered_results = [
    document
    for document in reranked_results
    if document["rerank_score"] >= 0.0
]

print_results(
    "RERANKING WITH THRESHOLD 0.0",
    filtered_results
)
