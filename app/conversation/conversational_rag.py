
import time

from app.conversation.history_manager import (
    history_manager
)

from app.conversation.query_rewriter import (
    rewrite_query
)

from app.generation.answer_generator import (
    generate_answer,
    DEFAULT_SCORE_THRESHOLD
)

from app.security.access_control import (
    resolve_access
)


# =====================================
# Secure Conversational RAG
# =====================================

def conversational_rag(
    question: str,
    user_id: str,
    session_id: str | None = None,
    top_k: int = 5,
    candidate_k: int = 10,
    department: str | None = None,
    score_threshold: float | None = DEFAULT_SCORE_THRESHOLD
) -> dict:

    start_time = time.perf_counter()

    # Validate inputs

    if not question.strip():
        raise ValueError(
            "Question cannot be empty."
        )

    if not user_id.strip():
        raise ValueError(
            "User ID cannot be empty."
        )

    question = question.strip()

    # Resolve current user permissions

    access = resolve_access(
        user_id=user_id,
        requested_department=department
    )

    # Create an authorized session if needed

    if session_id is None:

        session_id = history_manager.create_session(
            access_context=access
        )

    # Validate session and retrieve history

    history = history_manager.get_history(
        session_id=session_id,
        access_context=access
    )

    # Rewrite question using authorized history

    rewrite_start = time.perf_counter()

    standalone_question = rewrite_query(
        question=question,
        history=history
    )

    rewrite_latency = round(
        time.perf_counter() - rewrite_start,
        4
    )

    # Generate answer using authorized retrieval

    result = generate_answer(
        question=standalone_question,
        access_context=access,
        top_k=top_k,
        candidate_k=candidate_k,
        score_threshold=score_threshold
    )

    # Store complete conversation turn

    history_manager.add_turn(
        session_id=session_id,
        access_context=access,
        question=question,
        answer=result["answer"]
    )

    # Retrieve updated conversation history

    updated_history = history_manager.get_history(
        session_id=session_id,
        access_context=access
    )

    # Add conversation metadata

    result["session_id"] = session_id

    result["user_id"] = access.user_id

    result["allowed_departments"] = sorted(
        access.allowed_departments
    )

    result["question"] = question

    result["standalone_question"] = (
        standalone_question
    )

    result["query_rewritten"] = (
        question != standalone_question
    )

    result["history_messages"] = len(
        updated_history
    )

    result["rewrite_latency_seconds"] = (
        rewrite_latency
    )

    result["rag_latency_seconds"] = (
        result["latency_seconds"]
    )

    result["latency_seconds"] = round(
        time.perf_counter() - start_time,
        4
    )

    return result


# =====================================
# Print Test Results
# =====================================

def print_result(result: dict) -> None:

    print("\n" + "=" * 60)

    print("User ID:", result["user_id"])

    print("Session ID:", result["session_id"])

    print(
        "Allowed departments:",
        result["allowed_departments"]
    )

    print("Question:", result["question"])

    print(
        "Standalone question:",
        result["standalone_question"]
    )

    print(
        "Query rewritten:",
        result["query_rewritten"]
    )

    print("\nAnswer:")

    print(result["answer"])

    print("\nSources:")

    for source in result["sources"]:

        print(
            source["source_id"],
            source["filename"],
            source["department"]
        )

    print("\n========== REPORT ==========")

    print("Status:", result["status"])

    print(
        "Retrieved chunks:",
        result["retrieved_chunks"]
    )

    print(
        "History messages:",
        result["history_messages"]
    )

    print(
        "Rewrite latency:",
        result["rewrite_latency_seconds"]
    )

    print(
        "RAG latency:",
        result["rag_latency_seconds"]
    )

    print(
        "Total latency:",
        result["latency_seconds"]
    )

    print(
        "Generation token usage:",
        result["token_usage"]
    )


# =====================================
# Test Secure Conversational RAG
# =====================================

if __name__ == "__main__":

    from unittest.mock import patch

    # Test 1: First conversation turn

    print("\n========== FIRST TURN ==========")

    result = conversational_rag(
        question="What is the backup and recovery policy?",
        user_id="employee_005"
    )

    print_result(result)

    assert result["status"] == "success"

    assert result["history_messages"] == 2

    session_id = result["session_id"]


    # Test 2: Follow-up question

    print("\n========== FOLLOW-UP ==========")

    result = conversational_rag(
        question="What is its retention period?",
        user_id="employee_005",
        session_id=session_id
    )

    print_result(result)

    assert result["status"] == "success"

    assert result["history_messages"] == 4


    # Test 3: Cross-user session access

    print("\n========== SESSION OWNERSHIP ==========")

    with patch(
        __name__ + ".rewrite_query"
    ) as mock_rewriter:

        try:

            conversational_rag(
                question="Explain the previous answer.",
                user_id="employee_002",
                session_id=session_id
            )

        except PermissionError as error:

            print("Security check passed:", error)

        else:

            raise AssertionError(
                "Unauthorized session access allowed."
            )

        mock_rewriter.assert_not_called()


    # Test 4: Authorization scope changes

    print("\n========== SCOPE CHANGE ==========")

    with patch(
        __name__ + ".rewrite_query"
    ) as mock_rewriter:

        try:

            conversational_rag(
                question="Explain the previous backup policy.",
                user_id="employee_005",
                session_id=session_id,
                department="engineering"
            )

        except PermissionError as error:

            print("Security check passed:", error)

        else:

            raise AssertionError(
                "Session scope mismatch was allowed."
            )

        mock_rewriter.assert_not_called()


    # Test 5: New restricted session

    print("\n========== RESTRICTED SESSION ==========")

    result = conversational_rag(
        question="What is the backup and recovery policy?",
        user_id="employee_005",
        department="engineering"
    )

    print_result(result)

    assert result["session_id"] != session_id

    assert result["allowed_departments"] == [
        "engineering"
    ]

    assert result["history_messages"] == 2

    assert all(
        source["department"] == "engineering"
        for source in result["sources"]
    )


    # Test 6: Explicit unauthorized department

    print("\n========== UNAUTHORIZED DEPARTMENT ==========")

    with patch(
        __name__ + ".rewrite_query"
    ) as mock_rewriter:

        try:

            conversational_rag(
                question="What is the revenue recognition policy?",
                user_id="employee_001",
                department="finance"
            )

        except PermissionError as error:

            print("Security check passed:", error)

        else:

            raise AssertionError(
                "Unauthorized department access allowed."
            )

        mock_rewriter.assert_not_called()


    # Test 7: Inactive employee

    print("\n========== INACTIVE EMPLOYEE ==========")

    with patch(
        __name__ + ".rewrite_query"
    ) as mock_rewriter:

        try:

            conversational_rag(
                question="What is the finance policy?",
                user_id="employee_006"
            )

        except PermissionError as error:

            print("Security check passed:", error)

        else:

            raise AssertionError(
                "Inactive employee access allowed."
            )

        mock_rewriter.assert_not_called()


    print("\nAll conversational RAG tests passed.")
