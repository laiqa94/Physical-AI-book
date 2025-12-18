from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from ..models.book_content import BookContent
from ..models.chat_session import ChatSession
from ..utils.validation import ValidationUtility
from ..services.rag_service import RagService
import logging

logger = logging.getLogger(__name__)

class ContextValidator:
    """
    Service class for validating context before response generation
    """

    def __init__(self, db: Session, rag_service: RagService):
        """
        Initialize the context validator with required dependencies

        Args:
            db: Database session
            rag_service: RAG service for context retrieval
        """
        self.db = db
        self.rag_service = rag_service

    def validate_context_for_query(self, query: str, session_id: str) -> Dict:
        """
        Validate if the context for a session can answer a query

        Args:
            query: The user's query
            session_id: ID of the chat session

        Returns:
            Dictionary containing validation results
        """
        try:
            # Get the session to determine mode and selected text
            session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
            if not session:
                raise ValueError(f"Session {session_id} not found")

            # Get context based on mode
            if session.mode == "global_book_rag":
                # For global mode, retrieve relevant content using RAG
                context_results = self.rag_service.retrieve_relevant_content(query, top_k=5)
                context = "\n\n".join([result['text'] for result in context_results])
            elif session.mode == "selected_text_only":
                # For selected text mode, use the provided selected text
                context = session.selected_text or ""
            else:
                raise ValueError(f"Invalid session mode: {session.mode}")

            # Validate the context against the query
            validation_result = ValidationUtility.validate_context_relevance(query, context)

            # Also validate if the context can answer the query specifically
            answer_validation = ValidationUtility.validate_response_against_context(
                response="dummy_response",  # We're just checking if context could potentially answer
                context=context
            )

            logger.info(f"Context validation completed for session {session_id} - is_relevant: {validation_result['is_relevant']}")
            return {
                "is_relevant": validation_result["is_relevant"],
                "relevance_score": validation_result["relevance_score"],
                "can_answer": answer_validation["is_valid"],
                "groundedness_score": answer_validation["groundedness_score"],
                "details": {
                    "context_relevance": validation_result["details"],
                    "answer_validation": answer_validation["details"]
                }
            }

        except Exception as e:
            logger.error(f"Error validating context for query: {e}")
            raise

    def validate_selected_text_context(self, query: str, selected_text: str) -> Dict:
        """
        Validate if the selected text can answer a query

        Args:
            query: The user's query
            selected_text: The selected text to validate

        Returns:
            Dictionary containing validation results
        """
        try:
            # Validate the context against the query
            validation_result = ValidationUtility.validate_context_relevance(query, selected_text)

            # Check if the selected text is sufficient to answer the query
            answer_validation = ValidationUtility.validate_response_against_context(
                response="dummy_response",
                context=selected_text
            )

            logger.info(f"Selected text validation completed - is_relevant: {validation_result['is_relevant']}")
            return {
                "is_relevant": validation_result["is_relevant"],
                "relevance_score": validation_result["relevance_score"],
                "can_answer": answer_validation["is_valid"],
                "groundedness_score": answer_validation["groundedness_score"],
                "details": {
                    "context_relevance": validation_result["details"],
                    "answer_validation": answer_validation["details"]
                }
            }

        except Exception as e:
            logger.error(f"Error validating selected text context: {e}")
            raise

    def validate_mode_compliance(self, response: str, session_id: str, selected_text: Optional[str] = None) -> Dict:
        """
        Validate that the response complies with the session mode

        Args:
            response: The generated response
            session_id: ID of the chat session
            selected_text: Selected text (for selected_text_only mode)

        Returns:
            Dictionary containing mode compliance validation results
        """
        try:
            # Get the session to determine mode
            session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
            if not session:
                raise ValueError(f"Session {session_id} not found")

            # Validate mode compliance
            compliance_result = ValidationUtility.validate_mode_compliance(
                response=response,
                mode=session.mode,
                selected_text=selected_text or session.selected_text
            )

            logger.info(f"Mode compliance validation completed for session {session_id} - is_compliant: {compliance_result['is_compliant']}")
            return compliance_result

        except Exception as e:
            logger.error(f"Error validating mode compliance: {e}")
            raise

    def validate_context_isolation(self, response: str, session_id: str, original_context: str = None) -> Dict:
        """
        Validate that the response properly isolates context, especially for selected-text-only mode

        Args:
            response: The generated response
            session_id: ID of the chat session
            original_context: The original context provided to the model (optional)

        Returns:
            Dictionary containing context isolation validation results
        """
        try:
            # Get the session to determine mode and selected text
            session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
            if not session:
                raise ValueError(f"Session {session_id} not found")

            if session.mode == "selected_text_only":
                # For selected text mode, ensure response only uses the selected text
                selected_text = session.selected_text or ""

                # Check if the response contains information that's not in the selected text
                # This is a simplified check - in practice, you'd want more sophisticated NLP analysis
                response_lower = response.lower()
                selected_text_lower = selected_text.lower()

                # Look for indicators that external knowledge was used
                external_indicators = [
                    "according to the book",
                    "the book states",
                    "in the book",
                    "the text says",
                    "in chapter",
                    "on page",
                    "as mentioned in the full text"
                ]

                external_knowledge_used = any(indicator in response_lower for indicator in external_indicators
                                            if indicator not in selected_text_lower)

                # Check for consistency with selected text
                # This is a basic check - look for contradictions or information not present in selected text
                has_isolation_violation = external_knowledge_used

                # Use validation utility for more detailed checks
                isolation_validation = ValidationUtility.validate_response_against_context(
                    response=response,
                    context=selected_text
                )

                logger.info(f"Context isolation validation completed for selected-text mode session {session_id}")
                return {
                    "is_isolated": not has_isolation_violation and isolation_validation["is_valid"],
                    "has_external_knowledge_indicators": external_knowledge_used,
                    "groundedness_score": isolation_validation["groundedness_score"],
                    "has_hallucinations": isolation_validation["has_hallucinations"],
                    "details": {
                        "external_indicators_found": [indicator for indicator in external_indicators
                                                     if indicator in response_lower and indicator not in selected_text_lower],
                        "grounding_validation": isolation_validation["details"]
                    }
                }
            else:
                # For global_book_rag mode, validate that response uses retrieved context appropriately
                logger.info(f"Context isolation validation skipped for global mode session {session_id}")
                return {
                    "is_isolated": True,  # Global mode doesn't require strict isolation
                    "has_external_knowledge_indicators": False,
                    "groundedness_score": 1.0,
                    "has_hallucinations": False,
                    "details": {"message": "Global mode - isolation validation not applicable"}
                }

        except Exception as e:
            logger.error(f"Error validating context isolation: {e}")
            raise

    def validate_context_before_session_creation(self, mode: str, selected_text: Optional[str] = None) -> Dict:
        """
        Validate context before creating a session, especially for selected-text-only mode

        Args:
            mode: The session mode ("global_book_rag" or "selected_text_only")
            selected_text: The selected text (required for selected_text_only mode)

        Returns:
            Dictionary containing context validation results
        """
        try:
            if mode == "selected_text_only":
                if not selected_text or not selected_text.strip():
                    return {
                        "is_valid": False,
                        "reason": "Selected text is required for selected_text_only mode",
                        "confidence_score": 0.0
                    }

                # Check if selected text has sufficient content
                text_length = len(selected_text.strip())
                word_count = len(selected_text.split())

                if text_length < 10:
                    return {
                        "is_valid": False,
                        "reason": "Selected text is too short to provide meaningful context",
                        "confidence_score": 0.1,
                        "details": {
                            "text_length": text_length,
                            "word_count": word_count
                        }
                    }

                return {
                    "is_valid": True,
                    "reason": "Selected text is sufficient for context",
                    "confidence_score": 0.8,
                    "details": {
                        "text_length": text_length,
                        "word_count": word_count
                    }
                }

            elif mode == "global_book_rag":
                # For global mode, context is retrieved dynamically
                return {
                    "is_valid": True,
                    "reason": "Global mode will retrieve context dynamically",
                    "confidence_score": 1.0
                }

            else:
                return {
                    "is_valid": False,
                    "reason": f"Invalid mode: {mode}",
                    "confidence_score": 0.0
                }

        except Exception as e:
            logger.error(f"Error validating context before session creation: {e}")
            return {
                "is_valid": False,
                "reason": f"Validation error: {str(e)}",
                "confidence_score": 0.0
            }

    def validate_response_quality(self, response: str, query: str, context: str) -> Dict:
        """
        Validate the overall quality of the response

        Args:
            response: The generated response
            query: The original query
            context: The context used to generate the response

        Returns:
            Dictionary containing quality validation results
        """
        try:
            # Validate response quality
            quality_result = ValidationUtility.validate_response_quality(response, query)

            # Also validate that the response is grounded in the context
            grounding_result = ValidationUtility.validate_response_against_context(response, context)

            logger.info(f"Response quality validation completed - is_high_quality: {quality_result['is_high_quality']}")
            return {
                "is_high_quality": quality_result["is_high_quality"],
                "quality_score": quality_result["quality_score"],
                "is_well_grounded": grounding_result["is_valid"],
                "groundedness_score": grounding_result["groundedness_score"],
                "issues": quality_result["issues"],
                "details": {
                    "quality_validation": quality_result["details"],
                    "grounding_validation": grounding_result["details"]
                }
            }

        except Exception as e:
            logger.error(f"Error validating response quality: {e}")
            raise

    def pre_generation_validation(self, query: str, session_id: str) -> Dict:
        """
        Perform comprehensive validation before response generation

        Args:
            query: The user's query
            session_id: ID of the chat session

        Returns:
            Dictionary containing comprehensive validation results
        """
        try:
            # Get the session to determine mode and selected text
            session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
            if not session:
                raise ValueError(f"Session {session_id} not found")

            # Validate context
            context_validation = self.validate_context_for_query(query, session_id)

            # Perform additional validations based on mode
            if session.mode == "selected_text_only":
                # Validate selected text specifically
                selected_text_validation = self.validate_selected_text_context(
                    query, session.selected_text or ""
                )
            else:
                selected_text_validation = None

            logger.info(f"Pre-generation validation completed for session {session_id}")
            return {
                "context_validation": context_validation,
                "selected_text_validation": selected_text_validation,
                "can_proceed": context_validation["is_relevant"] or (selected_text_validation and selected_text_validation["is_relevant"]) if selected_text_validation else context_validation["is_relevant"],
                "recommendation": "proceed" if context_validation["is_relevant"] else "request_more_context"
            }

        except Exception as e:
            logger.error(f"Error in pre-generation validation: {e}")
            raise