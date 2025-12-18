import os
from typing import List, Dict, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import PointStruct, Distance, VectorParams
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class QdrantClientWrapper:
    """
    Wrapper class for Qdrant client to handle vector storage and retrieval operations
    """

    def __init__(self):
        # Get Qdrant configuration from environment
        self.qdrant_url = os.getenv("QDRANT_URL")
        self.qdrant_api_key = os.getenv("QDRANT_API_KEY")
        self.qdrant_host = os.getenv("QDRANT_HOST", "localhost")
        self.qdrant_port = int(os.getenv("QDRANT_PORT", 6333))

        # Initialize Qdrant client
        if self.qdrant_url and self.qdrant_api_key:
            # Use cloud instance
            self.client = QdrantClient(
                url=self.qdrant_url,
                api_key=self.qdrant_api_key,
                prefer_grpc=True
            )
        else:
            # Use local instance
            self.client = QdrantClient(
                host=self.qdrant_host,
                port=self.qdrant_port
            )

        # Collection name for book content embeddings
        self.collection_name = "book_content_embeddings"

        # Initialize the collection if it doesn't exist
        self._init_collection()

    def _init_collection(self):
        """
        Initialize the Qdrant collection for book content embeddings
        """
        try:
            # Check if collection exists
            collections = self.client.get_collections()
            collection_exists = any(col.name == self.collection_name for col in collections.collections)

            if not collection_exists:
                # Create collection with appropriate vector size (1024 for Cohere embeddings)
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=1024, distance=Distance.COSINE)
                )
                logger.info(f"Created Qdrant collection: {self.collection_name}")
            else:
                logger.info(f"Qdrant collection {self.collection_name} already exists")
        except Exception as e:
            logger.error(f"Error initializing Qdrant collection: {e}")
            raise

    def store_embedding(self, point_id: str, vector: List[float], payload: Dict):
        """
        Store an embedding vector with associated metadata

        Args:
            point_id: Unique identifier for the embedding
            vector: The embedding vector (list of floats)
            payload: Metadata to store with the embedding
        """
        try:
            points = [PointStruct(
                id=point_id,
                vector=vector,
                payload=payload
            )]

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            logger.debug(f"Stored embedding for point_id: {point_id}")
        except Exception as e:
            logger.error(f"Error storing embedding: {e}")
            raise

    def batch_store_embeddings(self, points: List[Dict]):
        """
        Store multiple embedding vectors in a batch

        Args:
            points: List of dictionaries with 'id', 'vector', and 'payload' keys
        """
        try:
            point_structs = [
                PointStruct(
                    id=point['id'],
                    vector=point['vector'],
                    payload=point['payload']
                )
                for point in points
            ]

            self.client.upsert(
                collection_name=self.collection_name,
                points=point_structs
            )
            logger.debug(f"Stored {len(points)} embeddings in batch")
        except Exception as e:
            logger.error(f"Error storing embeddings in batch: {e}")
            raise

    def search_similar(self, query_vector: List[float], top_k: int = 5, filters: Optional[Dict] = None) -> List[Dict]:
        """
        Search for similar embeddings to the query vector

        Args:
            query_vector: The query embedding vector
            top_k: Number of similar results to return
            filters: Optional filters to apply to the search

        Returns:
            List of similar points with payload and score
        """
        try:
            # Prepare filters if provided
            qdrant_filters = None
            if filters:
                filter_conditions = []
                for key, value in filters.items():
                    filter_conditions.append(
                        models.FieldCondition(
                            key=key,
                            match=models.MatchValue(value=value)
                        )
                    )

                if filter_conditions:
                    qdrant_filters = models.Filter(
                        must=filter_conditions
                    )

            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                query_filter=qdrant_filters
            )

            # Format results
            results = []
            for result in search_results:
                results.append({
                    'id': result.id,
                    'payload': result.payload,
                    'score': result.score
                })

            logger.debug(f"Found {len(results)} similar embeddings")
            return results
        except Exception as e:
            logger.error(f"Error searching for similar embeddings: {e}")
            raise

    def delete_embedding(self, point_id: str):
        """
        Delete an embedding by ID

        Args:
            point_id: The ID of the embedding to delete
        """
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=[point_id]
            )
            logger.debug(f"Deleted embedding with id: {point_id}")
        except Exception as e:
            logger.error(f"Error deleting embedding: {e}")
            raise

    def get_embedding(self, point_id: str) -> Optional[Dict]:
        """
        Retrieve a specific embedding by ID

        Args:
            point_id: The ID of the embedding to retrieve

        Returns:
            The embedding data or None if not found
        """
        try:
            records = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[point_id]
            )

            if records:
                record = records[0]
                return {
                    'id': record.id,
                    'payload': record.payload,
                    'vector': record.vector
                }
            return None
        except Exception as e:
            logger.error(f"Error retrieving embedding: {e}")
            raise

    def count_embeddings(self) -> int:
        """
        Get the total count of embeddings in the collection

        Returns:
            The number of embeddings in the collection
        """
        try:
            count_result = self.client.count(
                collection_name=self.collection_name
            )
            return count_result.count
        except Exception as e:
            logger.error(f"Error counting embeddings: {e}")
            raise

# Global instance for easy access
qdrant_client = QdrantClientWrapper()