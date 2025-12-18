from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from ..models.book_content import BookContent
from ..models.message_history import MessageHistory
from ..models.chat_session import ChatSession
from ..services.embedding_service import EmbeddingService
from ..services.book_content_service import BookContentService
from ..ai_services.cohere_client import CohereClient
from ..vector_store.qdrant_client import QdrantClientWrapper
from ..config.settings import settings
import logging
import uuid

logger = logging.getLogger(__name__)

class RagService:
    """
    Service class for handling the RAG (Retrieval-Augmented Generation) pipeline
    """

    def __init__(self,
                 db: Session,
                 embedding_service: EmbeddingService,
                 book_content_service: BookContentService,
                 cohere_client: CohereClient,
                 qdrant_client: QdrantClientWrapper):
        """
        Initialize the RAG service with required dependencies

        Args:
            db: Database session
            embedding_service: Service for handling embeddings
            book_content_service: Service for handling book content
            cohere_client: Cohere client for text generation
            qdrant_client: Qdrant client for vector search
        """
        self.db = db
        self.embedding_service = embedding_service
        self.book_content_service = book_content_service
        self.cohere_client = cohere_client
        self.qdrant_client = qdrant_client

    def retrieve_relevant_content(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve relevant book content based on the query using vector similarity search

        Args:
            query: The user's query
            top_k: Number of top results to retrieve

        Returns:
            List of dictionaries containing content information and relevance scores
        """
        try:
            # Search for similar content using the embedding service
            search_results = self.embedding_service.search_similar_content(
                query=query,
                top_k=top_k
            )

            # Format the results
            formatted_results = []
            for result in search_results:
                formatted_results.append({
                    'content_id': result['payload'].get('content_id'),
                    'text': result['payload'].get('text', ''),
                    'score': result['score'],
                    'source_path': result['payload'].get('source_path', ''),
                    'metadata': result['payload'].get('metadata', {})
                })

            logger.info(f"Retrieved {len(formatted_results)} relevant content items for query")
            return formatted_results

        except Exception as e:
            logger.error(f"Error retrieving relevant content: {e}")
            raise

    def generate_response(self, query: str, context: str, mode: str = "global_book_rag") -> Dict:
        """
        Generate a response based on the query and provided context

        Args:
            query: The user's query
            context: The context to use for generating the response
            mode: The mode of operation ("global_book_rag" or "selected_text_only")

        Returns:
            Dictionary containing the response and metadata
        """
        try:
            # Prepare the prompt based on the mode
            if mode == "global_book_rag":
                # For global book RAG, ensure the response is grounded in the context
                prompt = f"""
                You are an expert assistant for a technical book. Answer the user's question based ONLY on the provided context.
                Do not use any external knowledge or make assumptions beyond what is in the context.
                If the answer is not present in the provided context, explicitly state that the information is not available in the book.

                Context:
                {context}

                Question: {query}

                Answer:
                """
            elif mode == "selected_text_only":
                # For selected text only mode, use only the selected text
                prompt = f"""
                You are an expert assistant for a technical book. Answer the user's question based ONLY on the provided selected text.
                Do not use any external knowledge, the book content, or make assumptions beyond what is in the selected text.
                If the answer is not present in the selected text, explicitly state that the selected text does not contain enough information to answer the question.

                Selected Text:
                {context}

                Question: {query}

                Answer:
                """
            else:
                raise ValueError(f"Invalid mode: {mode}")

            # Generate response using Cohere
            response = self.cohere_client.generate_response(
                prompt=prompt,
                max_tokens=500,
                temperature=0.3
            )

            # Calculate confidence score based on context relevance
            confidence_score = self._calculate_confidence_score(query, context, response)

            logger.info(f"Generated response for query in {mode} mode")
            return {
                "response": response,
                "confidence_score": confidence_score,
                "mode": mode
            }

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise

    def _calculate_confidence_score(self, query: str, context: str, response: str) -> float:
        """
        Calculate a confidence score based on query, context, and response

        Args:
            query: The original query
            context: The context used for generation
            response: The generated response

        Returns:
            Confidence score between 0 and 1
        """
        try:
            # Simple confidence calculation based on keyword overlap and response length
            query_words = set(query.lower().split())
            context_words = set(context.lower().split())
            response_words = set(response.lower().split())

            # Calculate overlap between query and context
            query_context_overlap = len(query_words.intersection(context_words))
            query_coverage = query_context_overlap / len(query_words) if query_words else 1.0

            # Calculate overlap between response and context
            response_context_overlap = len(response_words.intersection(context_words))
            response_coverage = response_context_overlap / len(response_words) if response_words else 1.0

            # Combine scores with weights
            confidence = 0.6 * query_coverage + 0.4 * response_coverage

            # Ensure the score is between 0 and 1
            return min(1.0, max(0.0, confidence))
        except Exception as e:
            logger.error(f"Error calculating confidence score: {e}")
            # Return a default score if calculation fails
            return 0.5

    def process_query(self, session_id: str, query: str, mode: str = "global_book_rag",
                    selected_text: Optional[str] = None) -> Dict:
        """
        Process a user query through the full RAG pipeline

        Args:
            session_id: ID of the chat session
            query: The user's query
            mode: The mode of operation ("global_book_rag" or "selected_text_only")
            selected_text: Text selected by user in selected-text mode (optional)

        Returns:
            Dictionary containing the response and metadata
        """
        try:
            # Retrieve context based on mode
            if mode == "global_book_rag":
                # Retrieve relevant content from the book using vector search
                context_results = self.retrieve_relevant_content(query, top_k=5)

                # Combine the content for context
                context = "\n\n".join([result['text'] for result in context_results])

                # If no context was found, explicitly state this
                if not context.strip():
                    response = "I couldn't find any relevant information in the book to answer your question."
                    return {
                        "response": response,
                        "confidence_score": 0.0,
                        "mode": mode,
                        "sources": []
                    }

            elif mode == "selected_text_only":
                # Use only the selected text as context - strict isolation
                if not selected_text or not selected_text.strip():
                    response = "The selected text is empty, so I cannot answer your question based on it."
                    return {
                        "response": response,
                        "confidence_score": 0.0,
                        "mode": mode,
                        "sources": []
                    }

                # Validate that the selected text is sufficient to answer the query
                validation_result = self.validate_context_for_query(query, selected_text)
                if not validation_result["can_answer"]:
                    response = f"The selected text does not contain enough information to answer your question: '{query}'."
                    return {
                        "response": response,
                        "confidence_score": validation_result["confidence_score"],
                        "mode": mode,
                        "sources": []
                    }

                context = selected_text
                context_results = []  # No sources in selected text mode
            else:
                raise ValueError(f"Invalid mode: {mode}")

            # Generate response based on context
            response_data = self.generate_response(query, context, mode)

            # Prepare sources information
            sources = []
            if mode == "global_book_rag":
                for result in context_results:
                    sources.append({
                        "content_id": result['content_id'],
                        "source_path": result['source_path'],
                        "score": result['score'],
                        "text_preview": result['text'][:200] + "..." if len(result['text']) > 200 else result['text']
                    })

            # Add response to message history
            message_service = self._get_message_history_service()
            message_service.create_message(
                session_id=session_id,
                role="user",
                content=query
            )

            message_service.create_message(
                session_id=session_id,
                role="assistant",
                content=response_data['response'],
                context_used={"mode": mode, "context_length": len(context)},
                source_chunks=[result['content_id'] for result in context_results] if mode == "global_book_rag" else [],
                confidence_score=int(response_data['confidence_score'] * 100)
            )

            logger.info(f"Processed query for session {session_id} in {mode} mode")
            return {
                "response": response_data['response'],
                "confidence_score": response_data['confidence_score'],
                "mode": mode,
                "sources": sources
            }

        except Exception as e:
            logger.error(f"Error processing query: {e}")
            raise

    def process_query_with_context_validation(self, session_id: str, query: str, mode: str = "global_book_rag",
                                            selected_text: Optional[str] = None,
                                            validate_before_generation: bool = True) -> Dict:
        """
        Process a user query with comprehensive context validation before generation

        Args:
            session_id: ID of the chat session
            query: The user's query
            mode: The mode of operation ("global_book_rag" or "selected_text_only")
            selected_text: Text selected by user in selected-text mode (optional)
            validate_before_generation: Whether to validate context before generating response

        Returns:
            Dictionary containing the response and metadata
        """
        try:
            # Perform pre-generation validation if requested
            if validate_before_generation:
                validation_result = self._perform_pre_generation_validation(
                    query=query,
                    mode=mode,
                    selected_text=selected_text
                )

                # If validation indicates insufficient context, return appropriate response
                if not validation_result.get("can_proceed", True):
                    if mode == "selected_text_only":
                        response = f"The selected text does not contain enough information to answer your question: '{query}'."
                    else:
                        response = "I couldn't find sufficient relevant information in the book to answer your question."

                    return {
                        "response": response,
                        "confidence_score": validation_result.get("confidence_score", 0.0),
                        "mode": mode,
                        "sources": [],
                        "validation_result": validation_result
                    }

            # Process the query normally
            return self.process_query(session_id, query, mode, selected_text)

        except Exception as e:
            logger.error(f"Error processing query with validation: {e}")
            raise

    def _perform_pre_generation_validation(self, query: str, mode: str, selected_text: Optional[str] = None) -> Dict:
        """
        Perform comprehensive validation before response generation

        Args:
            query: The user's query
            mode: The mode of operation
            selected_text: Text selected by user in selected-text mode (optional)

        Returns:
            Dictionary containing validation results
        """
        if mode == "selected_text_only":
            if not selected_text or not selected_text.strip():
                return {
                    "can_proceed": False,
                    "confidence_score": 0.0,
                    "reason": "Selected text is empty"
                }

            # Validate that selected text is relevant to the query
            validation_result = self.validate_context_for_query(query, selected_text)
            return {
                "can_proceed": validation_result["can_answer"],
                "confidence_score": validation_result["confidence_score"],
                "reason": validation_result["reason"],
                "context_relevance": validation_result["confidence_score"]
            }
        else:  # global_book_rag mode
            # For global mode, we'll do a quick check by retrieving a few results
            try:
                quick_results = self.retrieve_relevant_content(query, top_k=3)
                if not quick_results:
                    return {
                        "can_proceed": False,
                        "confidence_score": 0.0,
                        "reason": "No relevant content found in book"
                    }

                # Check if any of the top results have sufficient content to answer
                combined_context = "\n\n".join([result['text'] for result in quick_results])
                context_validation = self.validate_context_for_query(query, combined_context)

                return {
                    "can_proceed": context_validation["can_answer"],
                    "confidence_score": context_validation["confidence_score"],
                    "reason": context_validation["reason"],
                    "context_relevance": context_validation["confidence_score"]
                }
            except:
                # If quick validation fails, assume we can proceed
                return {
                    "can_proceed": True,
                    "confidence_score": 0.5,
                    "reason": "Validation check failed, proceeding anyway",
                    "context_relevance": 0.5
                }

    def validate_context_for_query(self, query: str, context: str) -> Dict:
        """
        Validate if the provided context can answer the query

        Args:
            query: The user's query
            context: The context to validate against

        Returns:
            Dictionary containing validation results
        """
        try:
            # Simple validation: check if context contains keywords from the query
            query_words = set(query.lower().split())
            context_words = set(context.lower().split())

            # Calculate overlap
            overlap = len(query_words.intersection(context_words))
            can_answer = overlap > 0

            # Calculate a simple confidence score based on overlap
            confidence_score = overlap / len(query_words) if query_words else 0.0

            # Generate a reason for the validation
            if can_answer:
                reason = f"The context contains {overlap} of the key terms from your query."
            else:
                reason = "The context does not contain any key terms from your query."

            logger.info(f"Context validation completed - can_answer: {can_answer}, confidence: {confidence_score}")
            return {
                "can_answer": can_answer,
                "confidence_score": confidence_score,
                "reason": reason
            }

        except Exception as e:
            logger.error(f"Error validating context: {e}")
            raise

    def _get_message_history_service(self):
        """
        Get an instance of the MessageHistoryService (helper method)
        In a real implementation, this would be properly injected
        """
        # This is a simplified approach - in a real app, dependency injection would be used
        from .message_history_service import MessageHistoryService
        return MessageHistoryService(self.db)