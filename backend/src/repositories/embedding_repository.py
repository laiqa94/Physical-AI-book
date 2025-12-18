from typing import List, Optional
from sqlalchemy.orm import Session
from ..models.embeddings import Embedding
from ..vector_store.qdrant_client import QdrantClientWrapper
import logging
import json

logger = logging.getLogger(__name__)

class EmbeddingRepository:
    """
    Repository class for handling Embedding model database operations and Qdrant operations
    """

    def __init__(self, db: Session, qdrant_client: QdrantClientWrapper):
        """
        Initialize the repository with a database session and Qdrant client

        Args:
            db: Database session
            qdrant_client: Qdrant client for vector operations
        """
        self.db = db
        self.qdrant_client = qdrant_client

    def create(self, content_id: str, model_version: str,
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
        self.db.add(embedding)
        self.db.commit()
        self.db.refresh(embedding)
        logger.debug(f"Created embedding: {embedding}")
        return embedding

    def get_by_id(self, embedding_id: str) -> Optional[Embedding]:
        """
        Get an embedding by its ID

        Args:
            embedding_id: ID of the embedding to retrieve

        Returns:
            Embedding object if found, None otherwise
        """
        return self.db.query(Embedding).filter(Embedding.id == embedding_id).first()

    def get_by_content_id(self, content_id: str) -> Optional[Embedding]:
        """
        Get an embedding by its associated content ID

        Args:
            content_id: ID of the associated book content

        Returns:
            Embedding object if found, None otherwise
        """
        return self.db.query(Embedding).filter(Embedding.content_id == content_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Embedding]:
        """
        Get all embeddings with pagination

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Embedding objects
        """
        return self.db.query(Embedding).offset(skip).limit(limit).all()

    def update(self, embedding_id: str, model_version: Optional[str] = None,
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
        embedding = self.get_by_id(embedding_id)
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

    def delete(self, embedding_id: str) -> bool:
        """
        Delete an embedding from the database

        Args:
            embedding_id: ID of the embedding to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        embedding = self.get_by_id(embedding_id)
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

    def exists_by_content_id(self, content_id: str) -> bool:
        """
        Check if an embedding exists by its associated content ID

        Args:
            content_id: ID of the associated book content

        Returns:
            True if exists, False otherwise
        """
        return self.db.query(Embedding).filter(
            Embedding.content_id == content_id
        ).first() is not None

    def delete_by_content_id(self, content_id: str) -> bool:
        """
        Delete an embedding by its associated content ID

        Args:
            content_id: ID of the associated book content

        Returns:
            True if deletion was successful, False otherwise
        """
        embedding = self.get_by_content_id(content_id)
        if not embedding:
            return False

        try:
            self.db.delete(embedding)
            self.db.commit()
            logger.debug(f"Deleted embedding for content_id: {content_id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting embedding for content_id {content_id}: {e}")
            raise

    def store_embedding_vector(self, content_id: str, vector: List[float],
                              text: str, model_version: str,
                              metadata: Optional[dict] = None) -> bool:
        """
        Store an embedding vector in Qdrant

        Args:
            content_id: ID of the associated book content (used as point_id)
            vector: The embedding vector (list of floats)
            text: The original text that was embedded
            model_version: Version of the embedding model used
            metadata: Additional metadata to store with the embedding

        Returns:
            True if successful, False otherwise
        """
        try:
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
                vector=vector,
                payload=payload
            )

            logger.info(f"Successfully stored embedding vector for content_id: {content_id}")
            return True

        except Exception as e:
            logger.error(f"Error storing embedding vector for content_id {content_id}: {e}")
            raise

    def search_similar_vectors(self, query_vector: List[float], top_k: int = 5,
                              filters: Optional[dict] = None) -> List[dict]:
        """
        Search for similar vectors in Qdrant

        Args:
            query_vector: The query embedding vector
            top_k: Number of similar results to return
            filters: Optional filters to apply to the search

        Returns:
            List of dictionaries containing content_id, score, and text of similar content
        """
        try:
            # Search in Qdrant
            results = self.qdrant_client.search_similar(
                query_vector=query_vector,
                top_k=top_k,
                filters=filters
            )

            logger.info(f"Found {len(results)} similar vectors for query")
            return results

        except Exception as e:
            logger.error(f"Error searching for similar vectors: {e}")
            raise

    def delete_embedding_vector(self, content_id: str) -> bool:
        """
        Delete an embedding vector from Qdrant

        Args:
            content_id: ID of the associated content (used as point_id)

        Returns:
            True if successful, False otherwise
        """
        try:
            # Delete from Qdrant
            self.qdrant_client.delete_embedding(content_id)

            logger.info(f"Successfully deleted embedding vector for content_id: {content_id}")
            return True

        except Exception as e:
            logger.error(f"Error deleting embedding vector for content_id {content_id}: {e}")
            raise

    def get_embedding_vector(self, content_id: str) -> Optional[dict]:
        """
        Retrieve an embedding vector from Qdrant

        Args:
            content_id: ID of the associated content (used as point_id)

        Returns:
            The embedding data or None if not found
        """
        try:
            result = self.qdrant_client.get_embedding(content_id)
            logger.debug(f"Retrieved embedding vector for content_id: {content_id}")
            return result

        except Exception as e:
            logger.error(f"Error retrieving embedding vector for content_id {content_id}: {e}")
            raise

    def count_embeddings(self) -> int:
        """
        Get the total count of embeddings in Qdrant

        Returns:
            The number of embeddings in Qdrant
        """
        try:
            count = self.qdrant_client.count_embeddings()
            logger.info(f"Total embeddings in Qdrant: {count}")
            return count

        except Exception as e:
            logger.error(f"Error counting embeddings in Qdrant: {e}")
            raise