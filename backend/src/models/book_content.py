from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class BookContent(Base):
    """
    Represents the technical book's material, including text, structure, and metadata from Docusaurus
    """
    __tablename__ = "book_content"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)  # Title of the content section
    content = Column(Text, nullable=False)  # The actual text content of the book
    source_path = Column(String, nullable=False)  # Path in the Docusaurus structure
    embedding_vector = Column(String, nullable=True)  # Cohere-generated embedding vector for similarity search (stored as JSON string)
    metadata = Column(JSON, nullable=True)  # Additional metadata (authors, tags, hierarchy info)
    created_at = Column(DateTime, server_default=func.now())  # Timestamp when content was indexed
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())  # Timestamp when content was last updated

    def __repr__(self):
        return f"<BookContent(id={self.id}, title='{self.title}', source_path='{self.source_path}')>"

    def to_dict(self):
        """Convert the model instance to a dictionary"""
        return {
            "id": str(self.id),
            "title": self.title,
            "content": self.content,
            "source_path": self.source_path,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }