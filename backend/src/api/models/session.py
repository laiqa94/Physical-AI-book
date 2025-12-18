from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid

class CreateSessionRequest(BaseModel):
    """
    Request model for creating a new chat session
    """
    mode: str = Field(..., description="The mode of operation: 'global_book_rag' or 'selected_text_only'")
    selected_text: Optional[str] = Field(None, description="Text selected by user in selected-text mode")


class CreateSessionResponse(BaseModel):
    """
    Response model for session creation
    """
    session_id: str = Field(..., description="The unique identifier for the created session")
    session_token: str = Field(..., description="The session token for the created session")
    mode: str = Field(..., description="The mode of operation for the session")
    selected_text: Optional[str] = Field(None, description="Text selected by user in selected-text mode")
    created_at: datetime = Field(..., description="The timestamp when the session was created")
    is_active: bool = Field(..., description="Whether the session is currently active")


class GetSessionResponse(BaseModel):
    """
    Response model for getting session details
    """
    id: str = Field(..., description="The unique identifier for the session")
    session_token: str = Field(..., description="The session token")
    mode: str = Field(..., description="The mode of operation for the session")
    selected_text: Optional[str] = Field(None, description="Text selected by user in selected-text mode")
    created_at: datetime = Field(..., description="The timestamp when the session was created")
    updated_at: datetime = Field(..., description="The timestamp when the session was last updated")
    is_active: bool = Field(..., description="Whether the session is currently active")


class UpdateSessionRequest(BaseModel):
    """
    Request model for updating a chat session
    """
    mode: Optional[str] = Field(None, description="The mode of operation: 'global_book_rag' or 'selected_text_only'")
    selected_text: Optional[str] = Field(None, description="Text selected by user in selected-text mode")
    is_active: Optional[bool] = Field(None, description="Whether the session is currently active")