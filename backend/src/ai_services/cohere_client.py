import cohere
from typing import List, Dict, Optional
from backend.src.config import settings
import logging

logger = logging.getLogger(__name__)

class CohereClient:
    """
    Wrapper class for Cohere API to handle embeddings and text generation
    """

    def __init__(self):
        # Initialize Cohere client with API key from settings
        self.client = cohere.Client(api_key=settings.cohere_api_key)
        self.embed_model = settings.cohere_embed_model
        self.text_model = settings.cohere_model

    def embed_text(self, texts: List[str], input_type: str = "search_document") -> List[List[float]]:
        """
        Generate embeddings for the provided texts

        Args:
            texts: List of texts to embed
            input_type: Type of input (search_document, search_query, etc.)

        Returns:
            List of embedding vectors
        """
        try:
            response = self.client.embed(
                texts=texts,
                model=self.embed_model,
                input_type=input_type
            )
            logger.debug(f"Generated embeddings for {len(texts)} texts")
            return [item for item in response.embeddings]
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise

    def embed_single_text(self, text: str, input_type: str = "search_document") -> List[float]:
        """
        Generate embedding for a single text

        Args:
            text: Text to embed
            input_type: Type of input (search_document, search_query, etc.)

        Returns:
            Embedding vector
        """
        embeddings = self.embed_text([text], input_type)
        return embeddings[0] if embeddings else []

    def generate_response(self, prompt: str, max_tokens: Optional[int] = 500,
                         temperature: float = 0.3, preamble: Optional[str] = None) -> str:
        """
        Generate text response using Cohere's generate API

        Args:
            prompt: Input prompt for generation
            max_tokens: Maximum number of tokens to generate
            temperature: Controls randomness (0.0-1.0)
            preamble: Optional preamble to guide the model

        Returns:
            Generated text response
        """
        try:
            response = self.client.generate(
                model=self.text_model,
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                stop_sequences=["\n\n", "\nQuestion:", "Question:"],
                return_likelihoods="NONE"
            )

            if response.generations:
                generated_text = response.generations[0].text.strip()
                logger.debug(f"Generated response of length: {len(generated_text)}")
                return generated_text
            else:
                logger.warning("No generations returned from Cohere")
                return ""
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise

    def chat(self, message: str, conversation_id: Optional[str] = None,
             preamble: Optional[str] = None, chat_history: Optional[List[Dict]] = None) -> Dict:
        """
        Generate a chat response using Cohere's chat API

        Args:
            message: User's message
            conversation_id: Optional conversation ID for context
            preamble: Optional preamble to guide the model
            chat_history: Optional history of previous messages

        Returns:
            Dictionary containing response and metadata
        """
        try:
            response = self.client.chat(
                message=message,
                conversation_id=conversation_id,
                preamble=preamble,
                chat_history=chat_history,
                model=self.text_model
            )

            result = {
                "response": response.text,
                "conversation_id": response.conversation_id,
                "meta": response.meta
            }

            logger.debug(f"Generated chat response, conversation_id: {response.conversation_id}")
            return result
        except Exception as e:
            logger.error(f"Error in chat generation: {e}")
            raise

    def classify(self, inputs: List[str], examples: List[Dict[str, str]],
                 model: Optional[str] = None) -> List[str]:
        """
        Classify inputs using Cohere's classify API

        Args:
            inputs: List of inputs to classify
            examples: List of example classifications
            model: Model to use for classification

        Returns:
            List of classifications
        """
        try:
            response = self.client.classify(
                inputs=inputs,
                examples=examples,
                model=model or self.text_model
            )

            classifications = [classification.prediction for classification in response.classifications]
            logger.debug(f"Classified {len(inputs)} inputs")
            return classifications
        except Exception as e:
            logger.error(f"Error in classification: {e}")
            raise

# Global instance for easy access
cohere_client = CohereClient()