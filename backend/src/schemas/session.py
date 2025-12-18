from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CreateSessionRequest(BaseModel):
    mode: str  # "global_book_rag" or "selected_text_only"
    selected_text: Optional[str] = None  # Required for selected_text_only mode


class SessionResponse(BaseModel):
    id: str
    session_token: str
    mode: str
    selected_text: Optional[str]
    created_at: datetime
    updated_at: datetime
    is_active: bool