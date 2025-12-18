from typing import List, Optional
from sqlalchemy.orm import Session
from ..models.embeddings import Embedding
from ..database.database import get_db_context
from .base import BaseService
from ..vector_store.qdrant_client import QdrantClientWrapper
from ..ai_services.cohere_client import CohereClient
import logging
import json

logger = logging.getLogger(__name__)

class EmbeddingService(BaseService[Embedding]):
    """
    Service class for handling Embedding model operations and vector storage
    """

    def __init__(self, db: Session, qdrant_client: QdrantClientWrapper, cohere_client: CohereClient):
        """
        Initialize the service with a database session and vector store clients

        Args:
            db: Database session
            qdrant_client: Qdrant client for vector operations
            cohere_client: Cohere client for embedding generation
        """
        super().__init__(db)
        self.qdrant_client = qdrant_client
        self.cohere_client = cohere_client

    def create_embedding(self, content_id: str, model_version: str,
                        metadata: Optional[dict] = None) -> Embedding:
        """
        Create a new embedding entry in the database

        Args:
            content_id: ID of the associated book content
            model_version: Version of the embedding model used
            metadata: Additional embedding metadata

        Returns:
            Created Embedding object
        """
        embedding = Embedding(
            content_id=content_id,
            model_version=model_version,
            metadata=metadata
        )
        return self.create(embedding)

    def get_embedding_by_id(self, embedding_id: str) -> Optional[Embedding]:
        """
        Get an embedding by its ID

        Args:
            embedding_id: ID of the embedding to retrieve

        Returns:
            Embedding object if found, None otherwise
        """
        return self.db.query(Embedding).filter(Embedding.id == embedding_id).first()

    def get_embedding_by_content_id(self, content_id: str) -> Optional[Embedding]:
        """
        Get an embedding by its associated content ID

        Args:
            content_id: ID of the associated book content

        Returns:
            Embedding object if found, None otherwise
        """
        return self.db.query(Embedding).filter(Embedding.content_id == content_id).first()

    def get_all_embeddings(self, skip: int = 0, limit: int = 100) -> List[Embedding]:
        """
        Get all embeddings with pagination

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Embedding objects
        """
        return self.db.query(Embedding).offset(skip).limit(limit).all()

    def update_embedding(self, embedding_id: str, model_version: Optional[str] = None,
                        metadata: Optional[dict] = None) -> Optional[Embedding]:
        """
        Update an embedding

        Args:
            embedding_id: ID of the embedding to update
            model_version: New model version (optional)
            metadata: New metadata (optional)

        Returns:
            Updated Embedding object if found, None otherwise
        """
        embedding = self.get_embedding_by_id(embedding_id)
        if not embedding:
            return None

        update_data = {}
        if model_version is not None:
            update_data['model_version'] = model_version
        if metadata is not None:
            update_data['metadata'] = metadata

        for field, value in update_data.items():
            setattr(embedding, field, value)

        try:
            self.db.commit()
            self.db.refresh(embedding)
            logger.debug(f"Updated embedding: {embedding}")
            return embedding
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating embedding: {e}")
            raise

    def delete_embedding(self, embedding_id: str) -> bool:
        """
        Delete an embedding from the database

        Args:
            embedding_id: ID of the embedding to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        embedding = self.get_embedding_by_id(embedding_id)
        if not embedding:
            return False

        try:
            self.db.delete(embedding)
            self.db.commit()
            logger.debug(f"Deleted embedding: {embedding_id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting embedding: {e}")
            raise

    def generate_and_store_embedding(self, content_id: str, text: str, model_version: str,
                                    metadata: Optional[dict] = None) -> Optional[Embedding]:
        """
        Generate an embedding for the given text using Cohere and store it

        Args:
            content_id: ID of the associated book content
            text: Text to generate embedding for
            model_version: Version of the embedding model used
            metadata: Additional embedding metadata

        Returns:
            Created Embedding object if successful, None otherwise
        """
        try:
            # Generate embedding using Cohere
            embeddings = self.cohere_client.embed_text([text], input_type="search_document")
            embedding_vector = embeddings[0] if embeddings else None

            if not embedding_vector:
                logger.error(f"Failed to generate embedding for content_id: {content_id}")
                return None

            # Store the embedding in the database
            embedding = self.create_embedding(
                content_id=content_id,
                model_version=model_version,
                metadata=metadata
            )

            # Prepare payload for Qdrant
            payload = {
                "content_id": content_id,
                "text": text,
                "model_version": model_version
            }
            if metadata:
                payload.update(metadata)

            # Store the vector in Qdrant
            self.qdrant_client.store_embedding(
                point_id=content_id,
                vector=embedding_vector,
                payload=payload
            )

            logger.info(f"Successfully generated and stored embedding for content_id: {content_id}")
            return embedding

        except Exception as e:
            logger.error(f"Error generating and storing embedding: {e}")
            raise

    def search_similar_content(self, query: str, top_k: int = 5, filters: Optional[dict] = None) -> List[dict]:
        """
        Search for similar content using the Qdrant vector store

        Args:
            query: Query text to search for similar content
            top_k: Number of top results to return
            filters: Optional filters to apply to the search

        Returns:
            List of dictionaries containing content_id, score, and text of similar content
        """
        try:
            # Generate embedding for the query
            query_embeddings = self.cohere_client.embed_text([query], input_type="search_query")
            query_vector = query_embeddings[0] if query_embeddings else None

            if not query_vector:
                logger.error("Failed to generate embedding for query")
                return []

            # Search in Qdrant
            results = self.qdrant_client.search_similar(
                query_vector=query_vector,
                top_k=top_k,
                filters=filters
            )

            logger.info(f"Found {len(results)} similar content items for query")
            return results

        except Exception as e:
            logger.error(f"Error searching for similar content: {e}")
            raise

    def delete_embedding_and_vector(self, embedding_id: str, content_id: str) -> bool:
        """
        Delete an embedding from both database and Qdrant vector store

        Args:
            embedding_id: ID of the embedding to delete
            content_id: ID of the associated content (used to delete from Qdrant)

        Returns:
            True if deletion was successful, False otherwise
        """
        try:
            # Delete from database
            db_deleted = self.delete_embedding(embedding_id)

            # Delete from Qdrant
            self.qdrant_client.delete_embedding(content_id)

            return db_deleted

        except Exception as e:
            logger.error(f"Error deleting embedding from both DB and Qdrant: {e}")
            raise