from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser
from app.api.schemas import SessionHistoryResponse

from app.conversation.history_manager import (
    history_manager
)

from app.security.access_control import resolve_access


router = APIRouter(
    prefix="/sessions",
    tags=["Sessions"]
)


@router.get(
    "/{session_id}",
    response_model=SessionHistoryResponse
)
def get_session_history(
    session_id: str,
    user: CurrentUser,
    department: str | None = None
):

    try:

        access_context = resolve_access(
            user_id=user.user_id,
            requested_department=department
        )

        messages = history_manager.get_history(
            session_id=session_id,
            access_context=access_context
        )

        return {
            "session_id": session_id,
            "messages": messages
        }

    except (PermissionError, ValueError):

        raise HTTPException(
            status_code=404,
            detail="Session not found or inaccessible."
        ) from None


@router.delete("/{session_id}")
def delete_session(
    session_id: str,
    user: CurrentUser
):

    try:

        access_context = resolve_access(
            user_id=user.user_id
        )

        history_manager.delete_session(
            session_id=session_id,
            access_context=access_context
        )

        return {
            "message": "Session deleted successfully."
        }

    except (PermissionError, ValueError):

        raise HTTPException(
            status_code=404,
            detail="Session not found or inaccessible."
        ) from None