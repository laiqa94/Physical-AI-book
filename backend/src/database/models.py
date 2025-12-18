"""
Import all models here for Alembic to detect them
"""
from . import Base
from ..models.book_content import BookContent
from ..models.chat_session import ChatSession
from ..models.message_history import MessageHistory
from ..models.embeddings import Embedding

# Make sure all models are imported so Alembic can detect them
__all__ = ["Base", "BookContent", "ChatSession", "MessageHistory", "Embedding"]