from typing import Dict, List, Optional
from sqlalchemy.orm import Session
import re
import math
from ..models.book_content import BookContent
from ..models.message_history import MessageHistory
from ..utils.validation import ValidationUtility
import logging

logger = logging.getLogger(__name__)

class ResponseScoring:
    """
    Service class for calculating confidence scores for responses
    """

    def __init__(self, db: Session):
        """
        Initialize the response scoring service

        Args:
            db: Database session
        """
        self.db = db

    def calculate_response_confidence(self, response: str, query: str, context: str,
                                    sources: Optional[List[Dict]] = None,
                                    conversation_context: Optional[List[MessageHistory]] = None) -> float:
        """
        Calculate an overall confidence score for a response

        Args:
            response: The generated response
            query: The original query
            context: The context used to generate the response
            sources: List of sources used (optional)
            conversation_context: Previous messages in the conversation (optional)

        Returns:
            Confidence score between 0.0 and 1.0
        """
        try:
            # Calculate multiple confidence factors
            relevance_score = self._calculate_relevance_score(response, query, context)
            grounding_score = self._calculate_grounding_score(response, context)
            coherence_score = self._calculate_coherence_score(response, query)
            source_quality_score = self._calculate_source_quality_score(sources)
            conversation_consistency_score = self._calculate_conversation_consistency_score(
                response, conversation_context
            )

            # Weighted average of all factors
            weights = {
                'relevance': 0.25,
                'grounding': 0.25,
                'coherence': 0.15,
                'source_quality': 0.20,
                'conversation_consistency': 0.15
            }

            overall_confidence = (
                weights['relevance'] * relevance_score +
                weights['grounding'] * grounding_score +
                weights['coherence'] * coherence_score +
                weights['source_quality'] * source_quality_score +
                weights['conversation_consistency'] * conversation_consistency_score
            )

            # Ensure the score is between 0 and 1
            overall_confidence = max(0.0, min(1.0, overall_confidence))

            logger.info(f"Response confidence calculated: {overall_confidence:.2f}")
            return overall_confidence

        except Exception as e:
            logger.error(f"Error calculating response confidence: {e}")
            # Return a default low confidence score if calculation fails
            return 0.3

    def _calculate_relevance_score(self, response: str, query: str, context: str) -> float:
        """
        Calculate how relevant the response is to the query

        Args:
            response: The generated response
            query: The original query
            context: The context used to generate the response

        Returns:
            Relevance score between 0.0 and 1.0
        """
        try:
            # Use the validation utility to check relevance
            relevance_result = ValidationUtility.validate_context_relevance(query, context)
            context_relevance = relevance_result['relevance_score']

            # Also check if response contains query-related terms
            query_words = set(re.findall(r'\b\w+\b', query.lower()))
            response_words = set(re.findall(r'\b\w+\b', response.lower()))

            # Calculate overlap between query and response
            if query_words:
                response_query_overlap = len(query_words.intersection(response_words)) / len(query_words)
            else:
                response_query_overlap = 1.0  # If no query words, assume high relevance

            # Combine context relevance and response-query overlap
            relevance_score = 0.6 * context_relevance + 0.4 * response_query_overlap

            return max(0.0, min(1.0, relevance_score))

        except Exception as e:
            logger.error(f"Error calculating relevance score: {e}")
            return 0.5  # Default score if calculation fails

    def _calculate_grounding_score(self, response: str, context: str) -> float:
        """
        Calculate how well the response is grounded in the provided context

        Args:
            response: The generated response
            context: The context used to generate the response

        Returns:
            Grounding score between 0.0 and 1.0
        """
        try:
            # Use the validation utility to check grounding
            grounding_result = ValidationUtility.validate_response_against_context(response, context)
            return grounding_result['groundedness_score']

        except Exception as e:
            logger.error(f"Error calculating grounding score: {e}")
            return 0.5  # Default score if calculation fails

    def _calculate_coherence_score(self, response: str, query: str) -> float:
        """
        Calculate the coherence and quality of the response

        Args:
            response: The generated response
            query: The original query

        Returns:
            Coherence score between 0.0 and 1.0
        """
        try:
            # Check response length (too short might indicate low quality)
            words = response.split()
            if len(words) < 5:
                return 0.2  # Very short responses get low score
            elif len(words) < 20:
                return 0.5  # Short responses get medium score

            # Check for coherence indicators
            coherence_indicators = 0
            total_indicators = 0

            # Check for structural elements
            if '?' in response or '!' in response:  # Proper punctuation
                coherence_indicators += 1
            total_indicators += 1

            # Check for logical connectors
            logical_connectors = ['because', 'therefore', 'however', 'furthermore', 'thus', 'hence']
            response_lower = response.lower()
            for connector in logical_connectors:
                if connector in response_lower:
                    coherence_indicators += 1
                    break  # Count at most one logical connector
            total_indicators += 1

            # Calculate coherence score
            coherence_score = coherence_indicators / total_indicators if total_indicators > 0 else 0.5

            # Adjust based on response length
            length_factor = min(1.0, len(words) / 100)  # Cap at 100 words
            final_score = 0.7 * coherence_score + 0.3 * length_factor

            return max(0.0, min(1.0, final_score))

        except Exception as e:
            logger.error(f"Error calculating coherence score: {e}")
            return 0.5  # Default score if calculation fails

    def _calculate_source_quality_score(self, sources: Optional[List[Dict]]) -> float:
        """
        Calculate quality score based on the sources used

        Args:
            sources: List of sources used to generate the response

        Returns:
            Source quality score between 0.0 and 1.0
        """
        try:
            if not sources:
                return 0.3  # Low score if no sources

            if len(sources) == 0:
                return 0.3  # Low score if empty sources list

            # Calculate average relevance score of sources
            total_score = 0
            valid_sources = 0

            for source in sources:
                score = source.get('score', 0)
                if score > 0:  # Only count sources with a score
                    total_score += score
                    valid_sources += 1

            if valid_sources > 0:
                avg_score = total_score / valid_sources
                # Normalize the score to 0-1 range (assuming source scores are 0-1)
                source_quality_score = min(1.0, max(0.0, avg_score))
            else:
                source_quality_score = 0.5  # Default if no valid scores

            # Adjust based on number of sources (more sources might indicate better coverage)
            source_count_factor = min(1.0, len(sources) / 5)  # Cap at 5 sources
            final_score = 0.8 * source_quality_score + 0.2 * source_count_factor

            return max(0.0, min(1.0, final_score))

        except Exception as e:
            logger.error(f"Error calculating source quality score: {e}")
            return 0.5  # Default score if calculation fails

    def _calculate_conversation_consistency_score(self, response: str,
                                               conversation_context: Optional[List[MessageHistory]]) -> float:
        """
        Calculate consistency with the conversation context

        Args:
            response: The generated response
            conversation_context: Previous messages in the conversation

        Returns:
            Conversation consistency score between 0.0 and 1.0
        """
        try:
            if not conversation_context or len(conversation_context) < 2:
                # If no or minimal conversation context, return neutral score
                return 0.7

            # Check the last few messages for consistency
            recent_messages = conversation_context[-3:]  # Last 3 messages

            # Look for consistency indicators in the response
            consistency_indicators = 0
            total_indicators = 0

            # Check if response acknowledges previous context
            response_lower = response.lower()
            for msg in recent_messages:
                if msg.role == "user":
                    # Check if response addresses user's previous concerns
                    user_content = msg.content.lower()
                    # Simple check: if key terms from user message appear in response
                    user_words = set(user_content.split()[:10])  # First 10 words as key terms
                    response_words = set(response_lower.split())
                    if user_words.intersection(response_words):
                        consistency_indicators += 1
                total_indicators += 1

            if total_indicators > 0:
                consistency_score = consistency_indicators / total_indicators
            else:
                consistency_score = 0.7  # Neutral score if no context to check

            return max(0.0, min(1.0, consistency_score))

        except Exception as e:
            logger.error(f"Error calculating conversation consistency score: {e}")
            return 0.7  # Default score if calculation fails

    def calculate_context_confidence(self, query: str, retrieved_context: str,
                                   sources: Optional[List[Dict]] = None) -> float:
        """
        Calculate confidence in the retrieved context before generating a response

        Args:
            query: The original query
            retrieved_context: The context retrieved for answering
            sources: List of sources used to retrieve context

        Returns:
            Context confidence score between 0.0 and 1.0
        """
        try:
            # Check if context is sufficient
            if not retrieved_context or len(retrieved_context.strip()) < 10:
                return 0.1  # Very low confidence if context is empty or too short

            # Use validation utility to check relevance
            relevance_result = ValidationUtility.validate_context_relevance(query, retrieved_context)
            context_relevance = relevance_result['relevance_score']

            # Check source quality if available
            source_score = self._calculate_source_quality_score(sources)

            # Combine relevance and source quality
            context_confidence = 0.7 * context_relevance + 0.3 * source_score

            return max(0.0, min(1.0, context_confidence))

        except Exception as e:
            logger.error(f"Error calculating context confidence: {e}")
            return 0.3  # Default low confidence if calculation fails

    def calculate_multi_turn_confidence(self, response: str, query: str,
                                      conversation_history: List[Dict]) -> Dict:
        """
        Calculate confidence for multi-turn conversations

        Args:
            response: The generated response
            query: The current query
            conversation_history: History of the conversation

        Returns:
            Dictionary with detailed confidence breakdown
        """
        try:
            # Calculate standard confidence
            standard_confidence = self.calculate_response_confidence(response, query, "")

            # Calculate context consistency across turns
            context_consistency = 0.0
            if len(conversation_history) > 1:
                # Compare entities/topics mentioned across turns
                current_entities = set(re.findall(r'\b[A-Z][a-z]+\b', response))
                for turn in conversation_history[-3:]:  # Check last 3 turns
                    turn_entities = set(re.findall(r'\b[A-Z][a-z]+\b', turn.get('content', '')))
                    if current_entities and turn_entities:
                        overlap = len(current_entities.intersection(turn_entities))
                        if overlap > 0:
                            context_consistency = max(context_consistency,
                                                    overlap / max(len(current_entities), len(turn_entities)))

            # Calculate topical coherence
            topical_coherence = self._calculate_coherence_score(response, query)

            # Combine scores
            multi_turn_confidence = (0.5 * standard_confidence +
                                   0.3 * context_consistency +
                                   0.2 * topical_coherence)

            return {
                "overall_confidence": max(0.0, min(1.0, multi_turn_confidence)),
                "standard_confidence": standard_confidence,
                "context_consistency": context_consistency,
                "topical_coherence": topical_coherence,
                "is_coherent": topical_coherence > 0.5,
                "is_contextually_consistent": context_consistency > 0.3
            }

        except Exception as e:
            logger.error(f"Error calculating multi-turn confidence: {e}")
            return {
                "overall_confidence": 0.3,
                "standard_confidence": 0.3,
                "context_consistency": 0.0,
                "topical_coherence": 0.5,
                "is_coherent": False,
                "is_contextually_consistent": False
            }