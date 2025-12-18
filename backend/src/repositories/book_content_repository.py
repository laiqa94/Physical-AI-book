from typing import List, Optional
from sqlalchemy.orm import Session
from ..models.book_content import BookContent
import logging

logger = logging.getLogger(__name__)

class BookContentRepository:
    """
    Repository class for handling BookContent model database operations
    """

    def __init__(self, db: Session):
        """
        Initialize the repository with a database session

        Args:
            db: Database session
        """
        self.db = db

    def create(self, title: str, content: str, source_path: str,
               metadata: Optional[dict] = None, embedding_vector: Optional[str] = None) -> BookContent:
        """
        Create a new book content entry

        Args:
            title: Title of the content section
            content: The actual text content of the book
            source_path: Path in the Docusaurus structure
            metadata: Additional metadata (authors, tags, hierarchy info)
            embedding_vector: Cohere-generated embedding vector for similarity search

        Returns:
            Created BookContent object
        """
        book_content = BookContent(
            title=title,
            content=content,
            source_path=source_path,
            metadata=metadata,
            embedding_vector=embedding_vector
        )
        self.db.add(book_content)
        self.db.commit()
        self.db.refresh(book_content)
        logger.debug(f"Created book content: {book_content}")
        return book_content

    def get_by_id(self, content_id: str) -> Optional[BookContent]:
        """
        Get a book content entry by its ID

        Args:
            content_id: ID of the content to retrieve

        Returns:
            BookContent object if found, None otherwise
        """
        return self.db.query(BookContent).filter(BookContent.id == content_id).first()

    def get_by_source_path(self, source_path: str) -> Optional[BookContent]:
        """
        Get a book content entry by its source path

        Args:
            source_path: Path in the Docusaurus structure

        Returns:
            BookContent object if found, None otherwise
        """
        return self.db.query(BookContent).filter(BookContent.source_path == source_path).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[BookContent]:
        """
        Get all book content entries with pagination

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of BookContent objects
        """
        return self.db.query(BookContent).offset(skip).limit(limit).all()

    def update(self, content_id: str, title: Optional[str] = None,
               content: Optional[str] = None, source_path: Optional[str] = None,
               metadata: Optional[dict] = None, embedding_vector: Optional[str] = None) -> Optional[BookContent]:
        """
        Update a book content entry

        Args:
            content_id: ID of the content to update
            title: New title (optional)
            content: New content (optional)
            source_path: New source path (optional)
            metadata: New metadata (optional)
            embedding_vector: New embedding vector (optional)

        Returns:
            Updated BookContent object if found, None otherwise
        """
        book_content = self.get_by_id(content_id)
        if not book_content:
            return None

        update_data = {}
        if title is not None:
            update_data['title'] = title
        if content is not None:
            update_data['content'] = content
        if source_path is not None:
            update_data['source_path'] = source_path
        if metadata is not None:
            update_data['metadata'] = metadata
        if embedding_vector is not None:
            update_data['embedding_vector'] = embedding_vector

        for field, value in update_data.items():
            setattr(book_content, field, value)

        try:
            self.db.commit()
            self.db.refresh(book_content)
            logger.debug(f"Updated book content: {book_content}")
            return book_content
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating book content: {e}")
            raise

    def delete(self, content_id: str) -> bool:
        """
        Delete a book content entry

        Args:
            content_id: ID of the content to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        book_content = self.get_by_id(content_id)
        if not book_content:
            return False

        try:
            self.db.delete(book_content)
            self.db.commit()
            logger.debug(f"Deleted book content: {content_id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting book content: {e}")
            raise

    def search_by_title_or_content(self, query: str, limit: int = 10) -> List[BookContent]:
        """
        Search for book content by title or content

        Args:
            query: Search query string
            limit: Maximum number of results to return

        Returns:
            List of BookContent objects matching the query
        """
        from sqlalchemy import or_

        results = self.db.query(BookContent).filter(
            or_(
                BookContent.title.contains(query),
                BookContent.content.contains(query)
            )
        ).limit(limit).all()

        return results

    def exists_by_source_path(self, source_path: str) -> bool:
        """
        Check if a book content entry exists by its source path

        Args:
            source_path: Path in the Docusaurus structure

        Returns:
            True if exists, False otherwise
        """
        return self.db.query(BookContent).filter(
            BookContent.source_path == source_path
        ).first() is not None