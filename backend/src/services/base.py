from abc import ABC, abstractmethod
from typing import TypeVar, Generic, Optional, List, Dict, Any
from sqlalchemy.orm import Session
from backend.src.database.database import get_db_context
import logging

T = TypeVar('T')

logger = logging.getLogger(__name__)

class BaseService(ABC, Generic[T]):
    """
    Abstract base service class providing common functionality for all services
    """

    def __init__(self, db: Session):
        """
        Initialize the service with a database session

        Args:
            db: Database session
        """
        self.db = db

    def create(self, obj: T) -> T:
        """
        Create a new object in the database

        Args:
            obj: Object to create

        Returns:
            Created object
        """
        try:
            self.db.add(obj)
            self.db.commit()
            self.db.refresh(obj)
            logger.debug(f"Created object: {obj}")
            return obj
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating object: {e}")
            raise

    def get_by_id(self, id: Any) -> Optional[T]:
        """
        Get an object by its ID

        Args:
            id: Object ID

        Returns:
            Object if found, None otherwise
        """
        try:
            obj = self.db.query(self.model_class).filter(self.model_class.id == id).first()
            logger.debug(f"Retrieved object with ID {id}: {obj is not None}")
            return obj
        except Exception as e:
            logger.error(f"Error retrieving object by ID {id}: {e}")
            raise

    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """
        Get all objects with pagination

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of objects
        """
        try:
            objects = self.db.query(self.model_class).offset(skip).limit(limit).all()
            logger.debug(f"Retrieved {len(objects)} objects")
            return objects
        except Exception as e:
            logger.error(f"Error retrieving objects: {e}")
            raise

    def update(self, id: Any, **kwargs) -> Optional[T]:
        """
        Update an object by its ID

        Args:
            id: Object ID
            **kwargs: Fields to update

        Returns:
            Updated object if found, None otherwise
        """
        try:
            obj = self.get_by_id(id)
            if obj:
                for key, value in kwargs.items():
                    setattr(obj, key, value)
                self.db.commit()
                self.db.refresh(obj)
                logger.debug(f"Updated object with ID {id}")
                return obj
            logger.warning(f"Object with ID {id} not found for update")
            return None
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating object with ID {id}: {e}")
            raise

    def delete(self, id: Any) -> bool:
        """
        Delete an object by its ID

        Args:
            id: Object ID

        Returns:
            True if object was deleted, False if not found
        """
        try:
            obj = self.get_by_id(id)
            if obj:
                self.db.delete(obj)
                self.db.commit()
                logger.debug(f"Deleted object with ID {id}")
                return True
            logger.warning(f"Object with ID {id} not found for deletion")
            return False
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting object with ID {id}: {e}")
            raise

    @property
    @abstractmethod
    def model_class(self):
        """
        Abstract property to define the SQLAlchemy model class for this service
        """
        pass

    def execute_with_db_session(self, func, *args, **kwargs):
        """
        Execute a function with a database session context

        Args:
            func: Function to execute
            *args: Arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function

        Returns:
            Result of the function execution
        """
        with get_db_context() as db:
            service_instance = self.__class__(db)
            return func(service_instance, *args, **kwargs)