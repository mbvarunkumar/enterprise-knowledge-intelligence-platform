
import unittest

from dataclasses import replace
from unittest.mock import patch

from app.security.users import USERS

from app.security.access_control import (
    resolve_access,
    build_metadata_filter
)

from app.conversation.history_manager import (
    HistoryManager
)

from app.conversation.conversational_rag import (
    conversational_rag
)

from app.generation.answer_generator import (
    generate_answer
)

from app.retrieval.reranker import (
    rerank_documents
)

from app.retrieval.hybrid_retriever import (
    retrieve_hybrid
)


class TestSecurity(unittest.TestCase):

    def setUp(self):

        self.engineering_access = resolve_access(
            "employee_001"
        )

        self.unauthorized_document = {

            "id": "restricted_finance_001",

            "content": "Confidential finance information.",

            "metadata": {
                "department": "finance"
            },

            "bm25_score": 10.0
        }


    # =====================================
    # User and Role Authorization
    # =====================================

    def test_engineering_permissions(self):

        self.assertEqual(
            self.engineering_access.allowed_departments,
            frozenset({"engineering"})
        )


    def test_multiple_roles(self):

        access = resolve_access("employee_005")

        self.assertEqual(
            access.allowed_departments,
            frozenset({
                "engineering",
                "it_operations"
            })
        )


    def test_admin_permissions(self):

        access = resolve_access("admin_001")

        self.assertEqual(
            access.allowed_departments,
            frozenset({
                "engineering",
                "finance",
                "it_operations",
                "operations"
            })
        )


    def test_unknown_user(self):

        with self.assertRaises(PermissionError):

            resolve_access("unknown_employee")


    def test_inactive_user(self):

        with self.assertRaises(PermissionError):

            resolve_access("employee_006")


    def test_unauthorized_department(self):

        with self.assertRaises(PermissionError):

            resolve_access(
                "employee_001",
                requested_department="finance"
            )


    def test_empty_authorization_scope(self):

        access = replace(
            self.engineering_access,
            allowed_departments=frozenset()
        )

        with self.assertRaises(PermissionError):

            build_metadata_filter(access)


    # =====================================
    # Retrieval Security
    # =====================================

    @patch(
        "app.retrieval.hybrid_retriever.retrieve_bm25"
    )
    @patch(
        "app.retrieval.hybrid_retriever.retrieve_documents"
    )
    def test_hybrid_rejects_unauthorized_document(
        self,
        mock_semantic,
        mock_bm25
    ):

        mock_semantic.return_value = []

        mock_bm25.return_value = [
            self.unauthorized_document
        ]

        with self.assertRaises(PermissionError):

            retrieve_hybrid(
                query="What is the finance policy?",
                access_context=self.engineering_access
            )


    # =====================================
    # Reranker Security
    # =====================================

    @patch(
        "app.retrieval.reranker.get_reranker_model"
    )
    def test_reranker_rejects_unauthorized_document(
        self,
        mock_model
    ):

        with self.assertRaises(PermissionError):

            rerank_documents(
                query="What is the finance policy?",
                documents=[
                    self.unauthorized_document
                ],
                access_context=self.engineering_access
            )

        mock_model.assert_not_called()


    # =====================================
    # Answer Generation Security
    # =====================================

    @patch(
        "app.generation.answer_generator.get_rag_chain"
    )
    @patch(
        "app.generation.answer_generator.retrieve_and_rerank"
    )
    def test_llm_rejects_unauthorized_context(
        self,
        mock_retriever,
        mock_chain
    ):

        mock_retriever.return_value = [
            self.unauthorized_document
        ]

        with self.assertRaises(PermissionError):

            generate_answer(
                question="What is the finance policy?",
                access_context=self.engineering_access
            )

        mock_chain.assert_not_called()


    @patch(
        "app.generation.answer_generator.get_rag_chain"
    )
    @patch(
        "app.generation.answer_generator.retrieve_and_rerank"
    )
    def test_no_context_skips_llm(
        self,
        mock_retriever,
        mock_chain
    ):

        mock_retriever.return_value = []

        result = generate_answer(
            question="What is the finance policy?",
            access_context=self.engineering_access
        )

        self.assertEqual(
            result["status"],
            "no_context"
        )

        self.assertEqual(
            result["sources"],
            []
        )

        self.assertEqual(
            result["token_usage"]["total_tokens"],
            0
        )

        mock_chain.assert_not_called()


    # =====================================
    # Conversation Security
    # =====================================

    def test_cross_user_session_access(self):

        manager = HistoryManager()

        session_id = manager.create_session(
            self.engineering_access
        )

        finance_access = resolve_access(
            "employee_002"
        )

        with self.assertRaises(PermissionError):

            manager.get_history(
                session_id,
                finance_access
            )


    def test_session_scope_change(self):

        manager = HistoryManager()

        access = resolve_access("employee_005")

        session_id = manager.create_session(access)

        restricted_access = resolve_access(
            "employee_005",
            requested_department="engineering"
        )

        with self.assertRaises(PermissionError):

            manager.get_history(
                session_id,
                restricted_access
            )


    @patch(
        "app.conversation.conversational_rag.rewrite_query"
    )
    @patch(
        "app.conversation.conversational_rag.history_manager"
    )
    def test_role_revocation_blocks_history(
        self,
        mock_history_manager,
        mock_rewriter
    ):

        manager = HistoryManager()

        access = resolve_access("employee_005")

        session_id = manager.create_session(access)

        manager.add_turn(
            session_id,
            access,
            "What is the backup policy?",
            "Confidential IT backup information."
        )

        mock_history_manager.get_history.side_effect = (
            manager.get_history
        )

        # Simulate actual role revocation

        restricted_user = replace(
            USERS["employee_005"],
            roles=("engineering_employee",)
        )

        with patch.dict(
            USERS,
            {"employee_005": restricted_user}
        ):

            with self.assertRaises(PermissionError):

                conversational_rag(
                    question="Explain the previous policy.",
                    user_id="employee_005",
                    session_id=session_id
                )

        mock_rewriter.assert_not_called()


if __name__ == "__main__":

    unittest.main(verbosity=2)
