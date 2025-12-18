from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Optional
from backend.src.database.database import get_db
from backend.src.services.rag_service import RagService
from backend.src.services.embedding_service import EmbeddingService
from backend.src.services.book_content_service import BookContentService
from backend.src.services.context_validator import ContextValidator
from backend.src.ai_services.cohere_client import cohere_client
from backend.src.vector_store.qdrant_client import qdrant_client
from backend.src.api.models.validation import ValidateContextRequest, ValidateContextResponse

router = APIRouter(prefix="/validation", tags=["validation"])

@router.post("/context", response_model=ValidateContextResponse)
async def validate_context(
    request: ValidateContextRequest,
    db: Session = Depends(get_db)
):
    """
    Validate context without generating response
    """
    try:
        # Initialize services needed for validation
        embedding_service = EmbeddingService(db, qdrant_client, cohere_client)
        book_content_service = BookContentService(db)

        rag_service = RagService(
            db=db,
            embedding_service=embedding_service,
            book_content_service=book_content_service,
            cohere_client=cohere_client,
            qdrant_client=qdrant_client
        )

        context_validator = ContextValidator(db, rag_service)

        # Validate context based on mode
        if request.mode == "global_book_rag":
            # For global mode, retrieve relevant content and validate
            context_results = rag_service.retrieve_relevant_content(request.content, top_k=5)
            context = "\n\n".join([result['text'] for result in context_results]) if context_results else ""
        elif request.mode == "selected_text_only":
            # For selected text mode, use the provided context
            context = request.context or ""
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid mode. Must be one of: global_book_rag, selected_text_only"
            )

        # Validate if the context can answer the question
        validation_result = rag_service.validate_context_for_query(request.content, context)

        return ValidateContextResponse(
            can_answer=validation_result["can_answer"],
            confidence_score=validation_result["confidence_score"],
            reason=validation_result["reason"]
        )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error validating context: {str(e)}"
        )