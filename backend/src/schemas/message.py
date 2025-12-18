from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime

class CreateMessageRequest(BaseModel):
    content: str
    context_validation_only: Optional[bool] = False


class MessageResponse(BaseModel):
    message_id: str
    response: str
    sources: Optional[List[Dict]]
    confidence_score: Optional[float]
    mode: str
    timestamp: datetime