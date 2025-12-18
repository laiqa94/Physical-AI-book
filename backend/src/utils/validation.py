from typing import Dict, List, Optional
import re
from ..models.book_content import BookContent
import logging

logger = logging.getLogger(__name__)

class ValidationUtility:
    """
    Utility class for performing grounded accuracy checks and validation
    """

    @staticmethod
    def validate_response_against_context(response: str, context: str) -> Dict:
        """
        Validate that the response is grounded in the provided context

        Args:
            response: The generated response
            context: The context used to generate the response

        Returns:
            Dictionary containing validation results
        """
        try:
            # Check if response contains information that can be found in the context
            response_sentences = re.split(r'[.!?]+', response.lower().strip())
            context_lower = context.lower()

            # Count how many sentences from the response appear in the context
            grounded_sentences = 0
            total_sentences = 0

            for sentence in response_sentences:
                sentence = sentence.strip()
                if sentence:
                    total_sentences += 1
                    # Check if the sentence or a significant portion of it appears in the context
                    if sentence in context_lower:
                        grounded_sentences += 1
                    else:
                        # Check for partial matches with at least 3 words
                        words = sentence.split()
                        if len(words) >= 3:
                            # Look for at least 2 word matches in the context
                            matches = 0
                            for word in words:
                                if len(word) > 2 and word in context_lower:  # Ignore very short words
                                    matches += 1
                            if matches >= 2:
                                grounded_sentences += 1

            # Calculate groundedness score
            groundedness_score = grounded_sentences / total_sentences if total_sentences > 0 else 0.0

            # Check for hallucinations (information not in context)
            has_hallucinations = groundedness_score < 0.5  # Threshold can be adjusted

            # Check if response explicitly states information is not in context
            explicit_refusal_phrases = [
                "not in the provided context",
                "not present in the provided context",
                "not found in the book",
                "information is not available in the book",
                "selected text does not contain enough information",
                "not mentioned in the context",
                "not available in the provided text"
            ]

            is_explicit_refusal = any(phrase in response.lower() for phrase in explicit_refusal_phrases)

            logger.info(f"Response validation completed - groundedness: {groundedness_score:.2f}, hallucinations: {has_hallucinations}")
            return {
                "is_valid": not has_hallucinations or is_explicit_refusal,
                "groundedness_score": groundedness_score,
                "has_hallucinations": has_hallucinations,
                "is_explicit_refusal": is_explicit_refusal,
                "details": {
                    "total_sentences": total_sentences,
                    "grounded_sentences": grounded_sentences
                }
            }

        except Exception as e:
            logger.error(f"Error validating response against context: {e}")
            raise

    @staticmethod
    def validate_context_relevance(query: str, context: str) -> Dict:
        """
        Validate that the context is relevant to the query

        Args:
            query: The user's query
            context: The context to validate

        Returns:
            Dictionary containing relevance validation results
        """
        try:
            # Tokenize query and context
            query_words = set(re.findall(r'\b\w+\b', query.lower()))
            context_words = set(re.findall(r'\b\w+\b', context.lower()))

            # Remove common stop words for more accurate relevance calculation
            stop_words = {
                'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those'
            }

            query_keywords = query_words - stop_words
            context_keywords = context_words - stop_words

            # Calculate keyword overlap
            if query_keywords:
                overlap = len(query_keywords.intersection(context_keywords))
                relevance_score = overlap / len(query_keywords)
            else:
                relevance_score = 0.0

            # Check for semantic relevance using simple keyword matching
            is_relevant = relevance_score > 0.1  # Threshold can be adjusted

            logger.info(f"Context relevance validation completed - relevance: {relevance_score:.2f}, is_relevant: {is_relevant}")
            return {
                "is_relevant": is_relevant,
                "relevance_score": relevance_score,
                "details": {
                    "query_keywords_count": len(query_keywords),
                    "context_keywords_count": len(context_keywords),
                    "matching_keywords_count": len(query_keywords.intersection(context_keywords))
                }
            }

        except Exception as e:
            logger.error(f"Error validating context relevance: {e}")
            raise

    @staticmethod
    def validate_content_accuracy(content: str, book_content: List[BookContent]) -> Dict:
        """
        Validate that the provided content aligns with the book content

        Args:
            content: Content to validate
            book_content: List of book content objects to validate against

        Returns:
            Dictionary containing accuracy validation results
        """
        try:
            # Combine all book content for comparison
            combined_book_content = " ".join([bc.content for bc in book_content])

            # Check for accuracy by looking for matching phrases
            content_sentences = re.split(r'[.!?]+', content.lower().strip())
            book_content_lower = combined_book_content.lower()

            accurate_sentences = 0
            total_sentences = 0

            for sentence in content_sentences:
                sentence = sentence.strip()
                if sentence and len(sentence) > 10:  # Only check sentences with meaningful content
                    total_sentences += 1

                    # Check if sentence appears in book content
                    if sentence in book_content_lower:
                        accurate_sentences += 1
                    else:
                        # Check for partial matches
                        words = sentence.split()
                        if len(words) >= 3:
                            # Look for at least 50% word overlap
                            matches = sum(1 for word in words if len(word) > 2 and word in book_content_lower)
                            if matches >= len(words) * 0.5:
                                accurate_sentences += 1

            accuracy_score = accurate_sentences / total_sentences if total_sentences > 0 else 0.0
            is_accurate = accuracy_score > 0.5  # Threshold can be adjusted

            logger.info(f"Content accuracy validation completed - accuracy: {accuracy_score:.2f}, is_accurate: {is_accurate}")
            return {
                "is_accurate": is_accurate,
                "accuracy_score": accuracy_score,
                "details": {
                    "total_sentences": total_sentences,
                    "accurate_sentences": accurate_sentences
                }
            }

        except Exception as e:
            logger.error(f"Error validating content accuracy: {e}")
            raise

    @staticmethod
    def validate_mode_compliance(response: str, mode: str, selected_text: Optional[str] = None) -> Dict:
        """
        Validate that the response complies with the specified mode

        Args:
            response: The generated response
            mode: The mode of operation ("global_book_rag" or "selected_text_only")
            selected_text: The selected text (for selected_text_only mode)

        Returns:
            Dictionary containing mode compliance validation results
        """
        try:
            if mode == "selected_text_only":
                # In selected_text_only mode, ensure the response is based only on the selected text
                if selected_text:
                    # This is a simplified check - in practice, you'd want more sophisticated validation
                    # For now, just ensure the response doesn't claim information not in the selected text
                    context_lower = selected_text.lower()
                    response_lower = response.lower()

                    # Check if response contains information that's clearly not in the selected text
                    # This is a basic check and could be enhanced with more sophisticated NLP techniques
                    has_compliance_issues = False
                    compliance_issues = []

                    # Look for phrases that might indicate use of external knowledge
                    external_indicators = [
                        "according to the book",
                        "the book states",
                        "in the book",
                        "the text says",
                        "in chapter",
                        "on page"
                    ]

                    for indicator in external_indicators:
                        if indicator in response_lower and indicator not in context_lower:
                            has_compliance_issues = True
                            compliance_issues.append(f"Response contains '{indicator}' which is not in selected text")

                else:
                    # If no selected text was provided, the response should acknowledge this
                    has_compliance_issues = "selected text is empty" not in response_lower
                    compliance_issues = ["No selected text provided but mode is selected_text_only"] if has_compliance_issues else []

                is_compliant = not has_compliance_issues

            elif mode == "global_book_rag":
                # In global_book_rag mode, validate that response is grounded in book content
                # This is a basic check - responses should be grounded in retrieved content
                is_compliant = True  # For global mode, compliance is primarily about using retrieved content
                compliance_issues = []
            else:
                raise ValueError(f"Invalid mode: {mode}")

            logger.info(f"Mode compliance validation completed - is_compliant: {is_compliant}, mode: {mode}")
            return {
                "is_compliant": is_compliant,
                "compliance_issues": compliance_issues,
                "mode": mode
            }

        except Exception as e:
            logger.error(f"Error validating mode compliance: {e}")
            raise

    @staticmethod
    def validate_response_quality(response: str, query: str) -> Dict:
        """
        Validate the overall quality of the response

        Args:
            response: The generated response
            query: The original query

        Returns:
            Dictionary containing quality validation results
        """
        try:
            # Check if response is empty
            if not response or not response.strip():
                return {
                    "is_high_quality": False,
                    "quality_score": 0.0,
                    "issues": ["Response is empty"]
                }

            # Check if response is too short
            response_length = len(response.strip().split())
            is_too_short = response_length < 5

            # Check if response contains the query or related terms (indicating relevance)
            response_lower = response.lower()
            query_lower = query.lower()
            query_in_response = any(word in response_lower for word in query_lower.split() if len(word) > 3)

            # Check for politeness indicators
            polite_indicators = ["thank", "please", "sorry", "appreciate", "helpful"]
            politeness_score = sum(1 for indicator in polite_indicators if indicator in response_lower)

            # Calculate quality score based on multiple factors
            quality_score = 0.5  # Base score

            if not is_too_short:
                quality_score += 0.3
            if query_in_response:
                quality_score += 0.2
            if politeness_score > 0:
                quality_score += 0.1 * min(politeness_score, 3) / 3  # Cap politeness contribution

            # Ensure score is between 0 and 1
            quality_score = min(1.0, max(0.0, quality_score))

            issues = []
            if is_too_short:
                issues.append("Response is too short")
            if not query_in_response:
                issues.append("Response doesn't seem to address the query")

            is_high_quality = quality_score >= 0.6

            logger.info(f"Response quality validation completed - quality: {quality_score:.2f}, is_high_quality: {is_high_quality}")
            return {
                "is_high_quality": is_high_quality,
                "quality_score": quality_score,
                "issues": issues,
                "details": {
                    "response_length": response_length,
                    "query_in_response": query_in_response,
                    "politeness_score": politeness_score
                }
            }

        except Exception as e:
            logger.error(f"Error validating response quality: {e}")
            raise