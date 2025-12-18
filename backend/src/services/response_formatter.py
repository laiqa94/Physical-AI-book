from typing import Dict, List, Optional
from ..models.book_content import BookContent
import logging
import re

logger = logging.getLogger(__name__)

class ResponseFormatter:
    """
    Service class for formatting responses with source attribution and proper structure
    """

    def __init__(self):
        """
        Initialize the response formatter
        """
        pass

    def format_response_with_sources(self, response: str, sources: List[Dict],
                                   mode: str = "global_book_rag",
                                   confidence_score: Optional[float] = None) -> str:
        """
        Format a response with proper source attribution

        Args:
            response: The original response text
            sources: List of sources used to generate the response
            mode: The mode of operation ("global_book_rag" or "selected_text_only")
            confidence_score: Confidence score for the response

        Returns:
            Formatted response string with source attribution
        """
        try:
            # Start with the original response
            formatted_response = response.strip()

            # Add confidence score if available
            if confidence_score is not None:
                confidence_percentage = int(confidence_score * 100)
                formatted_response += f"\n\n**Confidence Level:** {confidence_percentage}%"

            # Add source attribution based on mode
            if mode == "global_book_rag" and sources:
                formatted_response += "\n\n**Sources:**"
                for i, source in enumerate(sources, 1):
                    source_path = source.get('source_path', 'Unknown source')
                    score = source.get('score', 0)
                    text_preview = source.get('text_preview', '')[:100] + "..." if len(source.get('text_preview', '')) > 100 else source.get('text_preview', '')

                    formatted_response += f"\n{i}. {source_path} (Relevance: {score:.2f})"
                    if text_preview:
                        formatted_response += f" - \"{text_preview}\""

            elif mode == "selected_text_only":
                formatted_response += f"\n\n**Note:** This response is based solely on the selected text provided by the user."

            # Add constitutional compliance notice
            formatted_response += "\n\n*This response is grounded in the provided context as per constitutional principles.*"

            logger.info(f"Response formatted with sources for {mode} mode")
            return formatted_response

        except Exception as e:
            logger.error(f"Error formatting response with sources: {e}")
            # Return original response if formatting fails
            return response

    def format_sources_section(self, sources: List[Dict]) -> str:
        """
        Format a dedicated sources section

        Args:
            sources: List of sources used to generate the response

        Returns:
            Formatted sources section string
        """
        try:
            if not sources:
                return "**Sources:** No specific sources used."

            sources_section = "**Sources:**\n"
            for i, source in enumerate(sources, 1):
                source_path = source.get('source_path', 'Unknown source')
                score = source.get('score', 0)
                content_id = source.get('content_id', 'Unknown ID')

                sources_section += f"{i}. {source_path} (ID: {content_id}, Relevance: {score:.2f})\n"

            return sources_section.strip()

        except Exception as e:
            logger.error(f"Error formatting sources section: {e}")
            return "**Sources:** Error formatting sources."

    def format_for_selected_text_mode(self, response: str, selected_text_preview: str = "") -> str:
        """
        Format response specifically for selected-text-only mode

        Args:
            response: The original response text
            selected_text_preview: Preview of the selected text used

        Returns:
            Formatted response for selected-text mode
        """
        try:
            formatted_response = response.strip()

            # Add note about selected text usage
            formatted_response += f"\n\n**Context:** This response is based solely on the following selected text:"
            if selected_text_preview:
                preview = selected_text_preview[:100] + "..." if len(selected_text_preview) > 100 else selected_text_preview
                formatted_response += f"\n> {preview}"

            formatted_response += f"\n\n**Constitutional Compliance:** Strictly adhering to selected-text-only mode - no external knowledge or book content beyond the selected text was used."

            logger.info("Response formatted for selected-text-only mode")
            return formatted_response

        except Exception as e:
            logger.error(f"Error formatting response for selected-text mode: {e}")
            return response

    def add_attribution_links(self, response: str, sources: List[Dict]) -> str:
        """
        Add attribution links to a response where appropriate

        Args:
            response: The original response text
            sources: List of sources used to generate the response

        Returns:
            Response with attribution links added
        """
        try:
            # This is a simplified implementation - in a real system, you'd have actual links
            if not sources:
                return response

            # Add a reference section at the end
            response_with_links = response.strip()

            # Identify if we need to add references based on mentions in the text
            reference_sources = []
            for source in sources:
                # Check if source content is referenced in the response
                source_text = source.get('text_preview', '')
                if source_text and len(source_text) > 10:  # Meaningful text
                    reference_sources.append(source)

            if reference_sources:
                response_with_links += "\n\n**References:**"
                for i, source in enumerate(reference_sources, 1):
                    source_path = source.get('source_path', 'Unknown source')
                    response_with_links += f"\n[{i}] {source_path}"

            logger.info(f"Attribution links added to response ({len(reference_sources)} sources)")
            return response_with_links

        except Exception as e:
            logger.error(f"Error adding attribution links: {e}")
            return response

    def format_error_response(self, error_message: str, mode: str = "global_book_rag") -> str:
        """
        Format a standardized error response

        Args:
            error_message: The error message to include
            mode: The mode of operation

        Returns:
            Formatted error response
        """
        try:
            if mode == "global_book_rag":
                response = f"I encountered an issue processing your request: {error_message}\n\n"
                response += "I can only provide answers based on the book's content. If you believe the information should be available, please try rephrasing your question."
            elif mode == "selected_text_only":
                response = f"I encountered an issue processing your request: {error_message}\n\n"
                response += "In selected-text-only mode, I can only use the text you've selected. If the selected text doesn't contain the information, I cannot answer the question."
            else:
                response = f"Error: {error_message}"

            # Add constitutional compliance notice
            response += "\n\n*This system adheres to constitutional principles of grounded accuracy and context obedience.*"

            logger.info(f"Error response formatted for {mode} mode")
            return response

        except Exception as e:
            logger.error(f"Error formatting error response: {e}")
            return f"An error occurred: {error_message}"

    def format_insufficient_context_response(self, query: str, mode: str = "global_book_rag") -> str:
        """
        Format a response when context is insufficient to answer the query

        Args:
            query: The original query
            mode: The mode of operation

        Returns:
            Formatted response for insufficient context
        """
        try:
            if mode == "global_book_rag":
                response = f"I couldn't find relevant information in the book to answer your question: '{query}'\n\n"
                response += "The RAG system searched the book content but couldn't retrieve sufficient context to provide an accurate answer."
            elif mode == "selected_text_only":
                response = f"The selected text does not contain enough information to answer your question: '{query}'\n\n"
                response += "In selected-text-only mode, I can only use the text you've selected to answer questions."
            else:
                response = f"Insufficient context to answer: '{query}'"

            # Add constitutional compliance notice
            response += "\n\n*As per constitutional principles, I only provide answers grounded in the provided context.*"

            logger.info(f"Insufficient context response formatted for {mode} mode")
            return response

        except Exception as e:
            logger.error(f"Error formatting insufficient context response: {e}")
            return f"Unable to answer: '{query}' - insufficient context"

    def format_response_with_metadata(self, response: str, sources: List[Dict],
                                    mode: str, confidence_score: Optional[float] = None,
                                    metadata: Optional[Dict] = None) -> Dict:
        """
        Format response with metadata for API responses

        Args:
            response: The original response text
            sources: List of sources used to generate the response
            mode: The mode of operation
            confidence_score: Confidence score for the response
            metadata: Additional metadata to include

        Returns:
            Dictionary containing formatted response and metadata
        """
        try:
            # Format the response text
            formatted_text = self.format_response_with_sources(
                response=response,
                sources=sources,
                mode=mode,
                confidence_score=confidence_score
            )

            # Prepare metadata
            result_metadata = {
                "mode": mode,
                "confidence_score": confidence_score,
                "source_count": len(sources) if sources else 0,
                "formatted_at": "TODO: Add timestamp",  # In a real implementation, add actual timestamp
            }

            if metadata:
                result_metadata.update(metadata)

            logger.info(f"Response formatted with metadata for {mode} mode")
            return {
                "response": formatted_text,
                "formatted_response": formatted_text,  # For backward compatibility
                "metadata": result_metadata,
                "sources": sources
            }

        except Exception as e:
            logger.error(f"Error formatting response with metadata: {e}")
            return {
                "response": response,
                "formatted_response": response,
                "metadata": {"error": str(e)},
                "sources": sources or []
            }