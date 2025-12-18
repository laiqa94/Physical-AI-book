from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class MessageHistory(Base):
    """
    Represents individual messages in a conversation
    """
    __tablename__ = "message_history"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(PostgresUUID(as_uuid=True), ForeignKey("chat_sessions.id"), nullable=False)  # Reference to the chat session
    role = Column(String, nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)  # The message content
    context_used = Column(JSON, nullable=True)  # Information about what context was used for this response
    source_chunks = Column(JSON, nullable=True)  # IDs of book content chunks used (for global mode)
    timestamp = Column(DateTime, server_default=func.now())  # When the message was created
    confidence_score = Column(Integer, nullable=True)  # Confidence in the response (0-100)

    def __repr__(self):
        return f"<MessageHistory(id={self.id}, session_id={self.session_id}, role='{self.role}')>"

    def to_dict(self):
        """Convert the model instance to a dictionary"""
        return {
            "id": str(self.id),
            "session_id": str(self.session_id),
            "role": self.role,
            "content": self.content,
            "context_used": self.context_used,
            "source_chunks": self.source_chunks,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "confidence_score": self.confidence_score
        }