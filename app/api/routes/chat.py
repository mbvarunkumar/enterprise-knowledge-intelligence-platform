import logging

from fastapi import APIRouter, HTTPException

from app.api.schemas import ChatRequest, ChatResponse
from app.api.dependencies import CurrentUser

from app.conversation.conversational_rag import (
    conversational_rag
)


logger = logging.getLogger(__name__)

router = APIRouter(tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(
    request: ChatRequest,
    user: CurrentUser
):

    try:

        result = conversational_rag(
            question=request.question,
            user_id=user.user_id,
            session_id=request.session_id,
            department=request.department,
            top_k=request.top_k
        )

        return result

    except PermissionError:

        raise HTTPException(
            status_code=403,
            detail="Access denied."
        ) from None

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from None

    except Exception:

        logger.exception("RAG request failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the request."
        ) from None