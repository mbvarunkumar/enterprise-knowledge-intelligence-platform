
from uuid import uuid4
from threading import RLock
from copy import deepcopy
from datetime import datetime, timezone

from app.security.access_control import (
    AccessContext,
    resolve_access,
    build_metadata_filter
)


MAX_HISTORY_MESSAGES = 10


class HistoryManager:

    def __init__(
        self,
        max_messages: int = MAX_HISTORY_MESSAGES
    ):

        if max_messages <= 0:
            raise ValueError(
                "max_messages must be positive."
            )

        self.sessions = {}

        self.max_messages = max_messages

        self._lock = RLock()


    # =====================================
    # Create Authorized Session
    # =====================================

    def create_session(
        self,
        access_context: AccessContext
    ) -> str:

        build_metadata_filter(access_context)

        session_id = str(uuid4())

        with self._lock:

            self.sessions[session_id] = {

                "user_id": access_context.user_id,

                "allowed_departments": (
                    access_context.allowed_departments
                ),

                "messages": [],

                "created_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

        return session_id


    # =====================================
    # Validate Session Authorization
    # =====================================

    def _validate_session(
        self,
        session_id: str,
        access_context: AccessContext
    ) -> dict:

        build_metadata_filter(access_context)

        session = self.sessions.get(session_id)

        if session is None:

            raise ValueError(
                "Session does not exist."
            )

        # Validate session ownership

        if session["user_id"] != access_context.user_id:

            raise PermissionError(
                "Access denied to this session."
            )

        # Validate authorization scope

        if (
            session["allowed_departments"]
            != access_context.allowed_departments
        ):

            raise PermissionError(
                "Session authorization scope has changed. "
                "Please start a new session."
            )

        return session


    # =====================================
    # Check Session Availability
    # =====================================

    def session_exists(
        self,
        session_id: str,
        access_context: AccessContext
    ) -> bool:

        with self._lock:

            try:

                self._validate_session(
                    session_id,
                    access_context
                )

                return True

            except (ValueError, PermissionError):

                return False


    # =====================================
    # Add Message
    # =====================================

    def add_message(
        self,
        session_id: str,
        access_context: AccessContext,
        role: str,
        content: str
    ) -> None:

        if role not in ("user", "assistant"):

            raise ValueError(
                "Role must be user or assistant."
            )

        if not content.strip():

            raise ValueError(
                "Message content cannot be empty."
            )

        with self._lock:

            session = self._validate_session(
                session_id,
                access_context
            )

            message = {

                "role": role,

                "content": content.strip(),

                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            session["messages"].append(message)

            session["messages"] = (
                session["messages"][-self.max_messages:]
            )


    # =====================================
    # Add Complete Conversation Turn
    # =====================================

    def add_turn(
        self,
        session_id: str,
        access_context: AccessContext,
        question: str,
        answer: str
    ) -> None:

        if not question.strip() or not answer.strip():

            raise ValueError(
                "Question and answer cannot be empty."
            )

        with self._lock:

            session = self._validate_session(
                session_id,
                access_context
            )

            timestamp = datetime.now(
                timezone.utc
            ).isoformat()

            messages = [

                {
                    "role": "user",
                    "content": question.strip(),
                    "timestamp": timestamp
                },

                {
                    "role": "assistant",
                    "content": answer.strip(),
                    "timestamp": timestamp
                }
            ]

            session["messages"].extend(messages)

            session["messages"] = (
                session["messages"][-self.max_messages:]
            )


    # =====================================
    # Get Authorized History
    # =====================================

    def get_history(
        self,
        session_id: str,
        access_context: AccessContext
    ) -> list[dict]:

        with self._lock:

            session = self._validate_session(
                session_id,
                access_context
            )

            return deepcopy(
                session["messages"]
            )


    # =====================================
    # Clear Conversation History
    # =====================================

    def clear_history(
        self,
        session_id: str,
        access_context: AccessContext
    ) -> None:

        with self._lock:

            session = self._validate_session(
                session_id,
                access_context
            )

            session["messages"].clear()


    # =====================================
    # Delete Session
    # =====================================

    def delete_session(
        self,
        session_id: str,
        access_context: AccessContext
    ) -> None:

        with self._lock:

            session = self.sessions.get(session_id)

            if session is None:

                raise ValueError(
                    "Session does not exist."
                )

            if session["user_id"] != access_context.user_id:

                raise PermissionError(
                    "Access denied to this session."
                )

            del self.sessions[session_id]


# Global history manager instance

history_manager = HistoryManager()


# =====================================
# Test Secure History Management
# =====================================

if __name__ == "__main__":

    import json

    # Test 1: Authorized session creation

    print("\n========== SESSION CREATION ==========")

    access = resolve_access("employee_005")

    session_id = history_manager.create_session(
        access_context=access
    )

    print("Session ID:", session_id)

    print("User ID:", access.user_id)

    print(
        "Allowed departments:",
        sorted(access.allowed_departments)
    )


    # Test 2: Store conversation

    print("\n========== ADD CONVERSATION ==========")

    history_manager.add_turn(
        session_id=session_id,
        access_context=access,
        question="What is the backup policy?",
        answer="TechNova has an internal backup policy."
    )

    history = history_manager.get_history(
        session_id=session_id,
        access_context=access
    )

    print(json.dumps(history, indent=4))

    assert len(history) == 2

    print("Conversation storage: PASSED")


    # Test 3: Another employee accesses session

    print("\n========== SESSION OWNERSHIP ==========")

    another_user = resolve_access("employee_002")

    try:

        history_manager.get_history(
            session_id=session_id,
            access_context=another_user
        )

    except PermissionError as error:

        print("Security check passed:", error)

    else:

        raise AssertionError(
            "Unauthorized session access was allowed."
        )


    # Test 4: Authorization scope changes

    print("\n========== SCOPE CHANGE ==========")

    restricted_access = resolve_access(
        user_id="employee_005",
        requested_department="engineering"
    )

    print(
        "Original scope:",
        sorted(access.allowed_departments)
    )

    print(
        "Current scope:",
        sorted(restricted_access.allowed_departments)
    )

    try:

        history_manager.get_history(
            session_id=session_id,
            access_context=restricted_access
        )

    except PermissionError as error:

        print("Security check passed:", error)

    else:

        raise AssertionError(
            "History access allowed after scope change."
        )


    # Test 5: New restricted session

    print("\n========== NEW RESTRICTED SESSION ==========")

    new_session_id = history_manager.create_session(
        access_context=restricted_access
    )

    new_history = history_manager.get_history(
        session_id=new_session_id,
        access_context=restricted_access
    )

    print("New session ID:", new_session_id)

    print("New session history:", new_history)

    assert new_history == []

    print("New session isolation: PASSED")


    # Test 6: Clear history

    print("\n========== CLEAR HISTORY ==========")

    history_manager.clear_history(
        session_id=session_id,
        access_context=access
    )

    cleared_history = history_manager.get_history(
        session_id=session_id,
        access_context=access
    )

    print("History after clearing:", cleared_history)

    assert cleared_history == []


    # Test 7: Delete old session

    print("\n========== DELETE SESSION ==========")

    history_manager.delete_session(
        session_id=session_id,
        access_context=restricted_access
    )

    exists = history_manager.session_exists(
        session_id=session_id,
        access_context=access
    )

    print("Session exists:", exists)

    assert not exists

    print("\nAll history security tests passed.")
