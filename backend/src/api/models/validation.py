from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime

class ValidateResponseRequest(BaseModel):
    """
    Request model for validating a response against context
    """
    response: str = Field(..., description="The response to validate")
    context: str = Field(..., description="The context used to generate the response")
    query: str = Field(..., description="The original query that generated the response")


class ValidateResponseResponse(BaseModel):
    """
    Response model for response validation
    """
    is_valid: bool = Field(..., description="Whether the response is valid according to context")
    groundedness_score: float = Field(..., description="Score indicating how well the response is grounded in context")
    has_hallucinations: bool = Field(..., description="Whether the response contains hallucinations")
    is_explicit_refusal: bool = Field(..., description="Whether the response explicitly refuses when context is insufficient")
    details: Dict = Field(..., description="Additional validation details")


class ValidateContextRelevanceRequest(BaseModel):
    """
    Request model for validating context relevance
    """
    query: str = Field(..., description="The user's query")
    context: str = Field(..., description="The context to validate")
    threshold: Optional[float] = Field(0.1, description="Minimum relevance threshold (0.0-1.0)")


class ValidateContextRelevanceResponse(BaseModel):
    """
    Response model for context relevance validation
    """
    is_relevant: bool = Field(..., description="Whether the context is relevant to the query")
    relevance_score: float = Field(..., description="Score indicating the relevance of context to query")
    details: Dict = Field(..., description="Additional relevance validation details")


class ValidateModeComplianceRequest(BaseModel):
    """
    Request model for validating mode compliance
    """
    response: str = Field(..., description="The response to validate")
    mode: str = Field(..., description="The mode of operation: 'global_book_rag' or 'selected_text_only'")
    selected_text: Optional[str] = Field(None, description="The selected text (for selected_text_only mode)")


class ValidateModeComplianceResponse(BaseModel):
    """
    Response model for mode compliance validation
    """
    is_compliant: bool = Field(..., description="Whether the response complies with the specified mode")
    compliance_issues: List[str] = Field(..., description="List of compliance issues found")
    mode: str = Field(..., description="The mode of operation validated")


class ValidateResponseQualityRequest(BaseModel):
    """
    Request model for validating response quality
    """
    response: str = Field(..., description="The response to validate")
    query: str = Field(..., description="The original query")
    context: Optional[str] = Field(None, description="The context used for the response")


class ValidateResponseQualityResponse(BaseModel):
    """
    Response model for response quality validation
    """
    is_high_quality: bool = Field(..., description="Whether the response is of high quality")
    quality_score: float = Field(..., description="Score indicating the quality of the response")
    issues: List[str] = Field(..., description="List of quality issues found")
    details: Dict = Field(..., description="Additional quality validation details")