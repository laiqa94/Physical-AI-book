from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, UUID
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class ChatSession(Base):
    """
    Represents a user's conversation with the chatbot, including history and context
    """
    __tablename__ = "chat_sessions"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PostgresUUID(as_uuid=True), nullable=True)  # Identifier for authenticated user (if implemented)
    session_token = Column(String, nullable=False)  # Anonymous session identifier
    mode = Column(String, nullable=False)  # "global_book_rag" or "selected_text_only"
    selected_text = Column(Text, nullable=True)  # Text selected by user in selected-text mode
    created_at = Column(DateTime, server_default=func.now())  # Session creation timestamp
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())  # Last activity timestamp
    is_active = Column(Boolean, default=True)  # Whether the session is currently active

    def __repr__(self):
        return f"<ChatSession(id={self.id}, mode='{self.mode}', is_active={self.is_active})>"

    def to_dict(self):
        """Convert the model instance to a dictionary"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id) if self.user_id else None,
            "session_token": self.session_token,
            "mode": self.mode,
            "selected_text": self.selected_text,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "is_active": self.is_active
        }