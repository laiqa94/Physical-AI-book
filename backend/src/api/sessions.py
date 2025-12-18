from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from backend.src.database.database import get_db
from backend.src.services.chat_session_service import ChatSessionService
from backend.src.api.models.session import CreateSessionRequest, CreateSessionResponse, GetSessionResponse

router = APIRouter(prefix="/sessions", tags=["sessions"])

@router.post("/", response_model=CreateSessionResponse)
async def create_session(
    request: CreateSessionRequest,
    db: Session = Depends(get_db)
):
    """
    Create a new chat session
    """
    try:
        # Validate mode
        valid_modes = ["global_book_rag", "selected_text_only"]
        if request.mode not in valid_modes:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid mode. Must be one of: {', '.join(valid_modes)}"
            )

        # For selected_text_only mode, selected_text is required
        if request.mode == "selected_text_only" and not request.selected_text:
            raise HTTPException(
                status_code=400,
                detail="selected_text is required for selected_text_only mode"
            )

        # Generate a session token
        session_token = str(uuid.uuid4())

        # Create session using the service
        session_service = ChatSessionService(db)
        chat_session = session_service.create_chat_session(
            session_token=session_token,
            mode=request.mode,
            selected_text=request.selected_text
        )

        # Return response using the API model
        return CreateSessionResponse(
            session_id=str(chat_session.id),
            session_token=chat_session.session_token,
            mode=chat_session.mode,
            selected_text=chat_session.selected_text,
            created_at=chat_session.created_at,
            is_active=chat_session.is_active
        )
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error creating session: {str(e)}"
        )

@router.get("/{session_id}", response_model=GetSessionResponse)
async def get_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get session details
    """
    try:
        session_service = ChatSessionService(db)
        chat_session = session_service.get_chat_session_by_id(session_id)

        if not chat_session:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )

        return GetSessionResponse(
            id=str(chat_session.id),
            session_token=chat_session.session_token,
            mode=chat_session.mode,
            selected_text=chat_session.selected_text,
            created_at=chat_session.created_at,
            updated_at=chat_session.updated_at,
            is_active=chat_session.is_active
        )
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving session: {str(e)}"
        )