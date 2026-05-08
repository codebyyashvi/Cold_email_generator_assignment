"""Data models for the cold email generator system."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class LeadProfile(BaseModel):
    """Represents a prospect or lead profile."""

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    title: Optional[str] = None
    company: Optional[str] = None
    industry: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    email: Optional[str] = None
    linkedin_url: Optional[str] = None
    website: Optional[str] = None

    @field_validator('first_name', 'last_name', 'full_name', mode='before')
    def strip_whitespace(cls, v):
        """Strip whitespace from name fields."""
        if isinstance(v, str):
            return v.strip() or None
        return v


class GenerationRequest(BaseModel):
    """Request payload for email generation."""

    product_description: str = Field(..., min_length=10)
    target_audience: str = Field(..., min_length=2)
    goal: str = "Book a discovery call"
    region: str = "UAE"
    lead: LeadProfile = Field(..., description="Lead profile is REQUIRED for email generation")
    
    @field_validator('lead')
    def validate_lead_data(cls, v):
        """Ensure lead has at least some identifying information."""
        if v is None:
            raise ValueError("Lead data is required for email generation")
        
        has_name = v.first_name or v.last_name or v.full_name
        has_company = v.company
        has_email = v.email
        
        if not (has_name or has_company or has_email):
            raise ValueError("Lead must have at least: name, company, or email address")
        
        return v


class SubjectLine(BaseModel):
    """Represents a generated subject line with scoring."""

    subject: str
    score_1_to_10: int
    reason: str
    style: Optional[str] = None


class UaeChange(BaseModel):
    """Represents a change made for UAE market adaptation."""

    what_changed: str
    why_changed: str
    reply_probability_impact: str


class UaeTransformation(BaseModel):
    """Details about how the email was transformed for UAE market."""

    tone_shift: str
    cta_change: str
    language_change: str
    relationship_focus: str


class IterationChange(BaseModel):
    """Represents a change made during iteration."""

    change: str
    why: str


class GenerationResponse(BaseModel):
    """Complete response with generated email and all variants."""

    original_email: str
    subject_lines: List[SubjectLine]
    uae_version: str
    uae_change_explanations: List[UaeChange]
    uae_transformation: UaeTransformation
    personalized_opening: str
    failure_analysis: List[str]
    iteration_before: str
    iteration_after: str
    iteration_change_explanations: List[IterationChange]
    system_thinking: Dict[str, str]
    pretty_output: str
    raw_model_output: str


class CsvBatchResponse(BaseModel):
    """Response from batch CSV processing."""

    processed_count: int
    results: List[GenerationResponse]
