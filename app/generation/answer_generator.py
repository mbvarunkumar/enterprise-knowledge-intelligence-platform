
import re
import time

from functools import lru_cache

from app.retrieval.reranker import (
    retrieve_and_rerank
)

from app.generation.context_builder import (
    build_context
)

from app.generation.prompts import (
    get_rag_prompt
)

from app.generation.llm import get_llm

from app.security.access_control import (
    AccessContext,
    resolve_access,
    build_metadata_filter,
    validate_retrieved_documents
)


DEFAULT_SCORE_THRESHOLD = -1.0


FALLBACK_ANSWER = (
    "I could not find sufficient information "
    "in the available TechNova documents "
    "to answer this question."
)


VALIDATION_FALLBACK = (
    "I could not generate an answer with "
    "verifiable source references. "
    "Please try rephrasing your question."
)


# =====================================
# Create RAG Chain
# =====================================

@lru_cache(maxsize=1)
def get_rag_chain():

    prompt = get_rag_prompt()

    llm = get_llm()

    chain = prompt | llm

    return chain


# =====================================
# Citation Normalization
# =====================================

def normalize_citations(answer: str) -> str:

    answer = re.sub(
        r"【\s*(S\d+)\s*】",
        r"[\1]",
        answer
    )

    return answer


# =====================================
# Extract Citations
# =====================================

def extract_citations(answer: str) -> list[str]:

    citations = re.findall(
        r"\[(S\d+)\]",
        answer
    )

    return list(dict.fromkeys(citations))


# =====================================
# Validate Citations
# =====================================

def validate_citations(
    answer: str,
    sources: list[dict]
) -> tuple[list[dict], list[str]]:

    cited_ids = extract_citations(answer)

    source_mapping = {

        source["source_id"]: source

        for source in sources
    }

    valid_sources = []

    invalid_citations = []

    for source_id in cited_ids:

        if source_id in source_mapping:

            valid_sources.append(
                source_mapping[source_id]
            )

        else:

            invalid_citations.append(
                source_id
            )

    return valid_sources, invalid_citations


# =====================================
# Secure Answer Generation
# =====================================

def generate_answer(
    question: str,
    access_context: AccessContext,
    top_k: int = 5,
    candidate_k: int = 10,
    score_threshold: float | None = DEFAULT_SCORE_THRESHOLD,
    include_contexts: bool = False
) -> dict:

    start_time = time.perf_counter()

    if not question.strip():

        raise ValueError(
            "Question cannot be empty."
        )

    question = question.strip()

    # Validate authorization scope

    build_metadata_filter(access_context)

    # Retrieve authorized relevant documents

    documents = retrieve_and_rerank(
        query=question,
        access_context=access_context,
        top_k=top_k,
        candidate_k=candidate_k,
        score_threshold=score_threshold
    )

    # Final security check before context building

    validate_retrieved_documents(
        documents,
        access_context
    )

    # Initialize response

    result = {

        "question": question,

        "answer": "",

        "sources": [],

        "retrieved_chunks": len(documents),

        "invalid_citations": [],

        "status": "",

        "token_usage": {
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0
        },

        "model": None,

        "latency_seconds": 0.0
    }

    # Return fallback without invoking LLM
    if include_contexts:
        result["retrieved_contexts"] = [
         document["content"]
         for document in documents
        ]

    if not documents:

        result["answer"] = FALLBACK_ANSWER

        result["status"] = "no_context"

        result["latency_seconds"] = round(
            time.perf_counter() - start_time,
            4
        )

        return result

    # Build context using authorized documents

    context, sources = build_context(documents)

    # Validate source authorization

    for source in sources:

        if (
            source.get("department")
            not in access_context.allowed_departments
        ):

            raise PermissionError(
                "Unauthorized source detected "
                "before answer generation."
            )

    # Invoke LLM

    chain = get_rag_chain()

    response = chain.invoke({

        "context": context,

        "question": question
    })

    if not isinstance(response.content, str):

        raise TypeError(
            "Expected text content from the LLM."
        )

    raw_answer = response.content.strip()

    answer = normalize_citations(raw_answer)

    # Validate generated citations

    valid_sources, invalid_citations = (
        validate_citations(
            answer,
            sources
        )
    )

    normalized_answer = " ".join(
        answer.split()
    )

    normalized_fallback = " ".join(
        FALLBACK_ANSWER.split()
    )

    # Determine response status

    if normalized_answer == normalized_fallback:

        result["answer"] = FALLBACK_ANSWER

        result["status"] = "insufficient_context"

    elif invalid_citations or not valid_sources:

        result["answer"] = VALIDATION_FALLBACK

        result["status"] = (
            "citation_validation_failed"
        )

    else:

        result["answer"] = answer

        result["sources"] = valid_sources

        result["status"] = "success"

    result["invalid_citations"] = (
        invalid_citations
    )

    # Capture token usage

    if response.usage_metadata is not None:

        result["token_usage"] = (
            response.usage_metadata
        )

    result["model"] = (
        response.response_metadata.get(
            "model_name"
        )
    )

    # Calculate total latency

    result["latency_seconds"] = round(
        time.perf_counter() - start_time,
        4
    )

    return result


# =====================================
# Test Secure Answer Generation
# =====================================

if __name__ == "__main__":

    import json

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

    for user_id, question, department in test_cases:

        print("\n" + "=" * 60)

        print("User ID:", user_id)

        print("Question:", question)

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

            result = generate_answer(
                question=question,
                access_context=access
            )

            print("\nGenerated answer:")

            print(result["answer"])

            print("\nSources:")

            for source in result["sources"]:

                print(
                    source["source_id"],
                    source["filename"],
                    source["department"]
                )

            print("\n========== REPORT ==========")

            print(
                "Status:",
                result["status"]
            )

            print(
                "Retrieved chunks:",
                result["retrieved_chunks"]
            )

            print(
                "Invalid citations:",
                result["invalid_citations"]
            )

            print(
                "Token usage:",
                json.dumps(result["token_usage"])
            )

            print(
                "Model:",
                result["model"]
            )

            print(
                "Latency:",
                result["latency_seconds"],
                "seconds"
            )

        except PermissionError as error:

            print("Access denied:", error)
