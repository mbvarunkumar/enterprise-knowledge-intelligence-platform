
from pathlib import Path


# =====================================
# Build Context and Source Mapping
# =====================================

def build_context(
    documents: list[dict]
) -> tuple[str, list[dict]]:

    context_parts = []

    sources = []

    for index, document in enumerate(
        documents,
        start=1
    ):

        # Generate request-specific source ID
        source_id = f"S{index}"

        # Extract document content and metadata
        metadata = document.get("metadata", {})

        content = document["content"]

        # Extract filename
        source_path = metadata.get(
            "source",
            "unknown"
        )

        filename = Path(source_path).name

        # Extract department
        department = metadata.get(
            "department",
            "unknown"
        )

        # Extract file type
        file_type = metadata.get(
            "file_type",
            "unknown"
        )

        # Extract human-readable page number
        page = metadata.get("page_label")

        if (
            page is None
            and metadata.get("page") is not None
        ):

            page = metadata["page"] + 1

        # Build formatted context block
        context_part = (
            f"[{source_id}]\n"
            f"Source: {filename}\n"
            f"Department: {department}\n"
            f"File type: {file_type}\n"
        )

        # Include page only when available
        if page is not None:

            context_part += f"Page: {page}\n"

        # Append retrieved document content
        context_part += f"Content:\n{content}"

        context_parts.append(context_part)

        # Build source mapping
        sources.append({
            "source_id": source_id,
            "chunk_id": document["id"],
            "filename": filename,
            "department": department,
            "file_type": file_type,
            "page": page,
            "rerank_score": document.get(
                "rerank_score"
            )
        })

    # Combine all context blocks
    separator = "\n\n" + "-" * 60 + "\n\n"

    context = separator.join(context_parts)

    return context, sources


# =====================================
# Test Context Builder
# =====================================

if __name__ == "__main__":

    import json

    from app.retrieval.reranker import (
        retrieve_and_rerank
    )

    query = "What is the testing strategy?"

    documents = retrieve_and_rerank(
        query=query,
        top_k=5,
        candidate_k=10,
        score_threshold=0.0
    )

    context, sources = build_context(documents)

    print("\n========== QUERY ==========")

    print(query)

    print("\n========== RETRIEVED CHUNKS ==========")

    print(len(documents))

    print("\n========== FORMATTED CONTEXT ==========")

    print(context)

    print("\n========== SOURCE MAPPING ==========")

    print(json.dumps(sources, indent=4))

    print("\n========== CONTEXT STATISTICS ==========")

    print("Total sources:", len(sources))

    print("Context characters:", len(context))

    print("Context words:", len(context.split()))
