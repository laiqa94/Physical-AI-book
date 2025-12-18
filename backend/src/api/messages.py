from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.src.database.database import get_db
from backend.src.services.chat_session_service import ChatSessionService
from backend.src.services.message_history_service import MessageHistoryService
from backend.src.services.rag_service import RagService
from backend.src.services.embedding_service import EmbeddingService
from backend.src.services.book_content_service import BookContentService
from backend.src.services.context_validator import ContextValidator
from backend.src.services.response_formatter import ResponseFormatter
from backend.src.services.response_scoring import ResponseScoring
from backend.src.ai_services.cohere_client import cohere_client
from backend.src.vector_store.qdrant_client import qdrant_client
from backend.src.api.models.message import CreateMessageRequest, CreateMessageResponse, GetMessageResponse, MessageHistoryResponse
from backend.src.api.models.validation import ValidateContextRequest
from backend.src.utils.validation import ValidationUtility

router = APIRouter(prefix="/messages", tags=["messages"])

@router.post("/{session_id}", response_model=CreateMessageResponse)
async def create_message(
    session_id: str,
    request: CreateMessageRequest,
    db: Session = Depends(get_db)
):
    """
    Send a message in a chat session and get a response
    """
    try:
        # Get the session to check if it exists and get its mode
        session_service = ChatSessionService(db)
        session = session_service.get_chat_session_by_id(session_id)

        if not session:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )

        if not session.is_active:
            raise HTTPException(
                status_code=400,
                detail="Session is not active"
            )

        # Initialize services needed for the RAG pipeline
        embedding_service = EmbeddingService(db, qdrant_client, cohere_client)
        book_content_service = BookContentService(db)

        rag_service = RagService(
            db=db,
            embedding_service=embedding_service,
            book_content_service=book_content_service,
            cohere_client=cohere_client,
            qdrant_client=qdrant_client
        )

        # Initialize validation and formatting services
        context_validator = ContextValidator(db, rag_service)
        response_formatter = ResponseFormatter()
        response_scoring = ResponseScoring(db)

        # If context_validation_only is True, validate the context without generating a response
        if request.context_validation_only:
            validation_result = context_validator.validate_context_for_query(
                query=request.content,
                session_id=session_id
            )

            # Format an appropriate response based on validation
            if validation_result["can_answer"]:
                response = f"Based on the available context, I can answer your question: '{request.content}'"
            else:
                response = f"Based on the available context, I cannot answer your question: '{request.content}'"

            # Create the user message
            message_service = MessageHistoryService(db)
            user_message = message_service.create_message(
                session_id=session_id,
                role="user",
                content=request.content
            )

            # Create a validation-only assistant message
            assistant_message = message_service.create_message(
                session_id=session_id,
                role="assistant",
                content=response,
                context_used={"validation_only": True},
                confidence_score=int(validation_result.get("relevance_score", 0.0) * 100)
            )

            return CreateMessageResponse(
                message_id=str(assistant_message.id),
                response=response,
                sources=[],  # No sources for validation-only
                confidence_score=validation_result.get("relevance_score", 0.0),
                mode=session.mode,
                timestamp=assistant_message.timestamp
            )

        # Create the user message first
        message_service = MessageHistoryService(db)
        user_message = message_service.create_message(
            session_id=session_id,
            role="user",
            content=request.content
        )

        # Process the query through the RAG pipeline with validation
        result = rag_service.process_query_with_context_validation(
            session_id=session_id,
            query=request.content,
            mode=session.mode,
            selected_text=session.selected_text if session.mode == "selected_text_only" else None,
            validate_before_generation=True
        )

        # Get the latest assistant message for this session
        assistant_message = message_service.get_latest_message_by_session_id(session_id)

        # If the latest message is the one we just created (user), get the one before that (assistant)
        if assistant_message and assistant_message.role == "user":
            # Get all messages and find the last assistant message
            all_messages = message_service.get_messages_by_session_id(session_id, skip=0, limit=10)
            for msg in reversed(all_messages):
                if msg.role == "assistant":
                    assistant_message = msg
                    break

        # Validate the response for mode compliance and grounding
        compliance_result = context_validator.validate_mode_compliance(
            response=result["response"],
            session_id=session_id
        )

        # Validate context isolation for selected-text mode
        if session.mode == "selected_text_only":
            isolation_result = context_validator.validate_context_isolation(
                response=result["response"],
                session_id=session_id
            )

            # If isolation is violated, format an appropriate response
            if not isolation_result["is_isolated"]:
                result["response"] = f"I apologize, but I must adhere to the selected-text-only mode. My response should only be based on the selected text you provided. {result['response']}"

        # Format the response with proper attribution and compliance notices
        formatted_response = response_formatter.format_response_with_sources(
            response=result["response"],
            sources=result.get("sources", []),
            mode=result["mode"],
            confidence_score=result.get("confidence_score")
        )

        # Calculate final confidence score using the response scoring service
        final_confidence = response_scoring.calculate_response_confidence(
            response=result["response"],
            query=request.content,
            context=session.selected_text if session.mode == "selected_text_only" else "retrieved_content"
        )

        # Return the response with the assistant message ID
        return CreateMessageResponse(
            message_id=str(assistant_message.id) if assistant_message else "",
            response=formatted_response,
            sources=result.get("sources", []),
            confidence_score=final_confidence,
            mode=result["mode"],
            timestamp=assistant_message.timestamp if assistant_message else None
        )
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing message: {str(e)}"
        )

@router.get("/{session_id}/history", response_model=MessageHistoryResponse)
async def get_message_history(
    session_id: str,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Get chat history for a session
    """
    try:
        # Verify session exists
        session_service = ChatSessionService(db)
        session = session_service.get_chat_session_by_id(session_id)

        if not session:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )

        # Get messages from the session
        message_service = MessageHistoryService(db)
        messages = message_service.get_messages_by_session_id(session_id, skip=offset, limit=limit)

        # Convert to response format
        message_responses = []
        for msg in messages:
            message_responses.append(GetMessageResponse(
                id=str(msg.id),
                session_id=str(msg.session_id),
                role=msg.role,
                content=msg.content,
                context_used=msg.context_used,
                source_chunks=msg.source_chunks,
                timestamp=msg.timestamp,
                confidence_score=msg.confidence_score
            ))

        # Get total count for pagination info
        all_messages = message_service.get_messages_by_session_id(session_id, skip=0, limit=10000)  # Large limit to get count
        total_count = len(all_messages)

        return MessageHistoryResponse(
            messages=message_responses,
            total_count=total_count,
            session_id=session_id
        )
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving message history: {str(e)}"
        )