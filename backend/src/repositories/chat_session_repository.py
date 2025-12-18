from typing import List, Optional
from sqlalchemy.orm import Session
from ..models.chat_session import ChatSession
import logging
import uuid

logger = logging.getLogger(__name__)

class ChatSessionRepository:
    """
    Repository class for handling ChatSession model database operations
    """

    def __init__(self, db: Session):
        """
        Initialize the repository with a database session

        Args:
            db: Database session
        """
        self.db = db

    def create(self, session_token: str, mode: str,
               user_id: Optional[uuid.UUID] = None,
               selected_text: Optional[str] = None) -> ChatSession:
        """
        Create a new chat session

        Args:
            session_token: Anonymous session identifier
            mode: "global_book_rag" or "selected_text_only"
            user_id: Identifier for authenticated user (if implemented)
            selected_text: Text selected by user in selected-text mode

        Returns:
            Created ChatSession object
        """
        chat_session = ChatSession(
            session_token=session_token,
            mode=mode,
            user_id=user_id,
            selected_text=selected_text
        )
        self.db.add(chat_session)
        self.db.commit()
        self.db.refresh(chat_session)
        logger.debug(f"Created chat session: {chat_session}")
        return chat_session

    def get_by_id(self, session_id: str) -> Optional[ChatSession]:
        """
        Get a chat session by its ID

        Args:
            session_id: ID of the session to retrieve

        Returns:
            ChatSession object if found, None otherwise
        """
        return self.db.query(ChatSession).filter(ChatSession.id == session_id).first()

    def get_by_token(self, session_token: str) -> Optional[ChatSession]:
        """
        Get a chat session by its token

        Args:
            session_token: Token of the session to retrieve

        Returns:
            ChatSession object if found, None otherwise
        """
        return self.db.query(ChatSession).filter(ChatSession.session_token == session_token).first()

    def get_active_sessions(self, user_id: Optional[uuid.UUID] = None) -> List[ChatSession]:
        """
        Get all active chat sessions, optionally filtered by user

        Args:
            user_id: Optional user ID to filter sessions

        Returns:
            List of active ChatSession objects
        """
        query = self.db.query(ChatSession).filter(ChatSession.is_active == True)
        if user_id:
            query = query.filter(ChatSession.user_id == user_id)

        return query.all()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[ChatSession]:
        """
        Get all chat sessions with pagination

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ChatSession objects
        """
        return self.db.query(ChatSession).offset(skip).limit(limit).all()

    def update(self, session_id: str, mode: Optional[str] = None,
               selected_text: Optional[str] = None,
               is_active: Optional[bool] = None) -> Optional[ChatSession]:
        """
        Update a chat session

        Args:
            session_id: ID of the session to update
            mode: New mode (optional)
            selected_text: New selected text (optional)
            is_active: New active status (optional)

        Returns:
            Updated ChatSession object if found, None otherwise
        """
        chat_session = self.get_by_id(session_id)
        if not chat_session:
            return None

        update_data = {}
        if mode is not None:
            update_data['mode'] = mode
        if selected_text is not None:
            update_data['selected_text'] = selected_text
        if is_active is not None:
            update_data['is_active'] = is_active

        for field, value in update_data.items():
            setattr(chat_session, field, value)

        try:
            self.db.commit()
            self.db.refresh(chat_session)
            logger.debug(f"Updated chat session: {chat_session}")
            return chat_session
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating chat session: {e}")
            raise

    def deactivate(self, session_id: str) -> bool:
        """
        Deactivate a chat session

        Args:
            session_id: ID of the session to deactivate

        Returns:
            True if deactivation was successful, False otherwise
        """
        chat_session = self.update(session_id, is_active=False)
        return chat_session is not None

    def delete(self, session_id: str) -> bool:
        """
        Delete a chat session

        Args:
            session_id: ID of the session to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        chat_session = self.get_by_id(session_id)
        if not chat_session:
            return False

        try:
            self.db.delete(chat_session)
            self.db.commit()
            logger.debug(f"Deleted chat session: {session_id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting chat session: {e}")
            raise

    def get_by_mode(self, mode: str, is_active: Optional[bool] = None) -> List[ChatSession]:
        """
        Get chat sessions by mode, optionally filtered by active status

        Args:
            mode: "global_book_rag" or "selected_text_only"
            is_active: Optional active status to filter sessions

        Returns:
            List of ChatSession objects matching the criteria
        """
        query = self.db.query(ChatSession).filter(ChatSession.mode == mode)
        if is_active is not None:
            query = query.filter(ChatSession.is_active == is_active)

        return query.all()

    def exists_by_token(self, session_token: str) -> bool:
        """
        Check if a chat session exists by its token

        Args:
            session_token: Token of the session

        Returns:
            True if exists, False otherwise
        """
        return self.db.query(ChatSession).filter(
            ChatSession.session_token == session_token
        ).first() is not None