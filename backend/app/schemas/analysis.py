from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Dict, List, Optional


class PaginationParams(BaseModel):
    """Schema for pagination parameters."""
    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    limit: int = Field(default=10, ge=1, le=100, description="Items per page")
    sort_by: str = Field(default="date_desc", description="Sort field: date_asc, date_desc, score_asc, score_desc")
    min_score: Optional[int] = Field(default=None, ge=0, le=100, description="Minimum score filter")
    max_score: Optional[int] = Field(default=None, ge=0, le=100, description="Maximum score filter")


class ResumeAnalysisRequest(BaseModel):
    """Schema for resume analysis request."""
    resume_text: str = Field(
        ..., 
        min_length=50,
        max_length=50000,
        description="Resume text to analyze (50-50,000 characters)"
    )
    job_description: Optional[str] = Field(
        default=None,
        min_length=10,
        max_length=15000,
        description="Optional job description to score CV relevance"
    )
    
    @validator("resume_text")
    def validate_resume_text(cls, v: str) -> str:
        """Validate resume text is not just whitespace."""
        if not v.strip():
            raise ValueError("Resume text cannot be empty or only whitespace")
        return v.strip()

    @validator("job_description")
    def validate_job_description(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if not v.strip():
            return None
        return v.strip()


class ScoreBreakdown(BaseModel):
    relevance: float = Field(..., ge=0.0, le=100.0)
    completeness: float = Field(..., ge=0.0, le=100.0)
    readability: float = Field(..., ge=0.0, le=100.0)
    overall: float = Field(..., ge=0.0, le=100.0)


class ParsedSections(BaseModel):
    personal_info: Dict[str, str] = Field(default_factory=dict)
    education: List[str] = Field(default_factory=list)
    experience: List[str] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)


class KeywordMatch(BaseModel):
    matched: List[str] = Field(default_factory=list)
    missing: List[str] = Field(default_factory=list)
    suggested: List[str] = Field(default_factory=list)


class ActionableTips(BaseModel):
    missing_sections: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    impact_recommendations: List[str] = Field(default_factory=list)


class AnalysisFeedback(BaseModel):
    """Schema for analysis feedback content."""
    strengths: List[str] = Field(..., min_items=1, max_items=10)
    weaknesses: List[str] = Field(..., min_items=1, max_items=10)
    suggestions: List[str] = Field(..., min_items=1, max_items=10)
    score_breakdown: Optional[ScoreBreakdown] = None
    parsed_sections: Optional[ParsedSections] = None
    keyword_match: Optional[KeywordMatch] = None
    actionable_tips: Optional[ActionableTips] = None
    formatting_notes: List[str] = Field(default_factory=list)


class AnalysisResponse(BaseModel):
    """Schema for detailed analysis response."""
    id: int
    user_id: int
    resume_text: str
    score: float = Field(..., ge=0.0, le=100.0, description="Score between 0 and 100")
    feedback: AnalysisFeedback
    created_at: datetime
    
    class Config:
        from_attributes = True


class AnalysisListResponse(BaseModel):
    """Schema for analysis list item (summary view)."""
    id: int
    score: float = Field(..., ge=0.0, le=100.0)
    resume_preview: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class AnalysisListPaginatedResponse(BaseModel):
    """Schema for paginated analysis list response."""
    items: List[AnalysisListResponse] = Field(description="List of analyses")
    total: int = Field(description="Total number of analyses")
    page: int = Field(description="Current page number")
    limit: int = Field(description="Items per page")
    pages: int = Field(description="Total number of pages")

    class Config:
        from_attributes = True


class ShareLinkResponse(BaseModel):
    """Schema for analysis share link response."""
    token: str
    share_url: str
    expires_at: datetime


class PublicAnalysisResponse(BaseModel):
    """Schema for publicly shared analysis response."""
    id: int
    resume_text: str
    score: float = Field(..., ge=0.0, le=100.0)
    feedback: AnalysisFeedback
    created_at: datetime
