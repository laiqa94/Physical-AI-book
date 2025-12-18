from typing import List, Optional
from sqlalchemy.orm import Session
from ..models.message_history import MessageHistory
import logging
import uuid

logger = logging.getLogger(__name__)

class MessageHistoryRepository:
    """
    Repository class for handling MessageHistory model database operations
    """

    def __init__(self, db: Session):
        """
        Initialize the repository with a database session

        Args:
            db: Database session
        """
        self.db = db

    def create(self, session_id: str, role: str, content: str,
               context_used: Optional[dict] = None,
               source_chunks: Optional[list] = None,
               confidence_score: Optional[int] = None) -> MessageHistory:
        """
        Create a new message in the history

        Args:
            session_id: ID of the chat session
            role: "user" or "assistant"
            content: The message content
            context_used: Information about what context was used for this response
            source_chunks: IDs of book content chunks used (for global mode)
            confidence_score: Confidence in the response (0-100)

        Returns:
            Created MessageHistory object
        """
        message = MessageHistory(
            session_id=session_id,
            role=role,
            content=content,
            context_used=context_used,
            source_chunks=source_chunks,
            confidence_score=confidence_score
        )
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        logger.debug(f"Created message: {message}")
        return message

    def get_by_id(self, message_id: str) -> Optional[MessageHistory]:
        """
        Get a message by its ID

        Args:
            message_id: ID of the message to retrieve

        Returns:
            MessageHistory object if found, None otherwise
        """
        return self.db.query(MessageHistory).filter(MessageHistory.id == message_id).first()

    def get_by_session_id(self, session_id: str, skip: int = 0, limit: int = 50) -> List[MessageHistory]:
        """
        Get all messages for a specific session with pagination

        Args:
            session_id: ID of the session
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of MessageHistory objects for the session
        """
        return self.db.query(MessageHistory).filter(
            MessageHistory.session_id == session_id
        ).order_by(MessageHistory.timestamp).offset(skip).limit(limit).all()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[MessageHistory]:
        """
        Get all messages with pagination

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of MessageHistory objects
        """
        return self.db.query(MessageHistory).offset(skip).limit(limit).all()

    def get_user_messages_by_session_id(self, session_id: str) -> List[MessageHistory]:
        """
        Get all user messages for a specific session

        Args:
            session_id: ID of the session

        Returns:
            List of user MessageHistory objects for the session
        """
        return self.db.query(MessageHistory).filter(
            MessageHistory.session_id == session_id,
            MessageHistory.role == "user"
        ).order_by(MessageHistory.timestamp).all()

    def get_assistant_messages_by_session_id(self, session_id: str) -> List[MessageHistory]:
        """
        Get all assistant messages for a specific session

        Args:
            session_id: ID of the session

        Returns:
            List of assistant MessageHistory objects for the session
        """
        return self.db.query(MessageHistory).filter(
            MessageHistory.session_id == session_id,
            MessageHistory.role == "assistant"
        ).order_by(MessageHistory.timestamp).all()

    def update(self, message_id: str, content: Optional[str] = None,
               context_used: Optional[dict] = None,
               source_chunks: Optional[list] = None,
               confidence_score: Optional[int] = None) -> Optional[MessageHistory]:
        """
        Update a message

        Args:
            message_id: ID of the message to update
            content: New content (optional)
            context_used: New context used (optional)
            source_chunks: New source chunks (optional)
            confidence_score: New confidence score (optional)

        Returns:
            Updated MessageHistory object if found, None otherwise
        """
        message = self.get_by_id(message_id)
        if not message:
            return None

        update_data = {}
        if content is not None:
            update_data['content'] = content
        if context_used is not None:
            update_data['context_used'] = context_used
        if source_chunks is not None:
            update_data['source_chunks'] = source_chunks
        if confidence_score is not None:
            update_data['confidence_score'] = confidence_score

        for field, value in update_data.items():
            setattr(message, field, value)

        try:
            self.db.commit()
            self.db.refresh(message)
            logger.debug(f"Updated message: {message}")
            return message
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating message: {e}")
            raise

    def delete(self, message_id: str) -> bool:
        """
        Delete a message

        Args:
            message_id: ID of the message to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        message = self.get_by_id(message_id)
        if not message:
            return False

        try:
            self.db.delete(message)
            self.db.commit()
            logger.debug(f"Deleted message: {message_id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting message: {e}")
            raise

    def delete_by_session_id(self, session_id: str) -> int:
        """
        Delete all messages for a specific session

        Args:
            session_id: ID of the session

        Returns:
            Number of deleted messages
        """
        messages = self.db.query(MessageHistory).filter(
            MessageHistory.session_id == session_id
        ).all()

        deleted_count = 0
        for message in messages:
            try:
                self.db.delete(message)
                deleted_count += 1
            except Exception as e:
                logger.error(f"Error deleting message {message.id}: {e}")
                self.db.rollback()
                raise

        if deleted_count > 0:
            try:
                self.db.commit()
                logger.debug(f"Deleted {deleted_count} messages for session: {session_id}")
            except Exception as e:
                logger.error(f"Error committing deletion: {e}")
                self.db.rollback()
                raise

        return deleted_count

    def get_latest_by_session_id(self, session_id: str) -> Optional[MessageHistory]:
        """
        Get the latest message for a specific session

        Args:
            session_id: ID of the session

        Returns:
            Latest MessageHistory object for the session, or None if not found
        """
        return self.db.query(MessageHistory).filter(
            MessageHistory.session_id == session_id
        ).order_by(MessageHistory.timestamp.desc()).first()

    def exists_by_id(self, message_id: str) -> bool:
        """
        Check if a message exists by its ID

        Args:
            message_id: ID of the message

        Returns:
            True if exists, False otherwise
        """
        return self.db.query(MessageHistory).filter(
            MessageHistory.id == message_id
        ).first() is not None