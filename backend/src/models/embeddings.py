from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class Embedding(Base):
    """
    Represents metadata about vector representations of book content for semantic search
    Note: The actual embedding vectors are stored in Qdrant, but we keep metadata in SQL
    """
    __tablename__ = "embeddings"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content_id = Column(PostgresUUID(as_uuid=True), ForeignKey("book_content.id"), nullable=False)  # Reference to the associated book content
    model_version = Column(String, nullable=False)  # Version of the embedding model used
    created_at = Column(DateTime, server_default=func.now())  # When the embedding was generated
    metadata = Column(JSON, nullable=True)  # Additional embedding metadata

    def __repr__(self):
        return f"<Embedding(id={self.id}, content_id={self.content_id}, model_version='{self.model_version}')>"

    def to_dict(self):
        """Convert the model instance to a dictionary"""
        return {
            "id": str(self.id),
            "content_id": str(self.content_id),
            "model_version": self.model_version,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "metadata": self.metadata
        }