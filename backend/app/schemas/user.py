from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from typing import Optional, Dict


class UserBase(BaseModel):
    """Base schema for user with email."""
    email: EmailStr

    @validator("email")
    def normalize_email(cls, v: str) -> str:
        return str(v).strip().lower()


class UserCreate(UserBase):
    """Schema for user creation."""
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    password: str = Field(
        ..., 
        min_length=8,
        max_length=72,
        description="Password must be at least 8 characters and at most 72 bytes (bcrypt limit)"
    )
    
    @validator("password")
    def validate_password(cls, v: str) -> str:
        """Validate password strength."""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if len(v.encode('utf-8')) > 72:
            raise ValueError("Password is too long (maximum 72 bytes)")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        if not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter")
        return v

    @validator("full_name")
    def validate_full_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        value = v.strip()
        if len(value) < 2:
            raise ValueError("Full name must be at least 2 characters")
        return value


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str = Field(..., min_length=1)
    remember_me: bool = False

    @validator("email")
    def normalize_login_email(cls, v: str) -> str:
        return str(v).strip().lower()


class UserResponse(UserBase):
    """Schema for user response (without sensitive data)."""
    id: int
    created_at: datetime
    is_premium: bool = False
    subscription_plan: str = "free"
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    oauth_provider: Optional[str] = None
    email_verified: bool = False
    is_active: bool = True
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema for authentication token response."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for token payload data."""
    email: Optional[str] = None


class UserStatsResponse(BaseModel):
    """Schema for user statistics response."""
    total_analyses: int = Field(description="Total number of analyses performed")
    average_score: Optional[float] = Field(description="Average resume score across all analyses")
    total_characters_analyzed: int = Field(description="Total characters analyzed across all resumes")
    first_analysis_date: Optional[datetime] = Field(description="Date of first analysis")
    latest_analysis_date: Optional[datetime] = Field(description="Date of most recent analysis")
    analyses_this_month: int = Field(description="Number of analyses in current month")
    score_distribution: Dict[str, int] = Field(
        default_factory=dict,
        description="Distribution buckets for scores"
    )
    
    class Config:
        from_attributes = True


class UserUpdateRequest(BaseModel):
    """Schema for updating user account settings."""
    email: Optional[EmailStr] = None
    current_password: Optional[str] = None
    new_password: Optional[str] = Field(default=None, min_length=8, max_length=72)

    @validator("new_password")
    def validate_new_password(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if len(v.encode('utf-8')) > 72:
            raise ValueError("Password is too long (maximum 72 bytes)")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        if not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter")
        return v
