from pydantic import BaseModel
from typing import Optional

class ValidateContextRequest(BaseModel):
    content: str  # The question to validate
    context: Optional[str] = None  # The context to validate against (for selected-text mode)
    mode: str  # "global_book_rag" or "selected_text_only"


class ValidateContextResponse(BaseModel):
    can_answer: bool
    confidence_score: float
    reason: str