from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.analysis import Analysis
    from app.models.subscription import Subscription


class User(Base):
    """User model for authentication and authorization."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=True)  # Nullable for OAuth-only users
    
    # OAuth fields
    oauth_provider = Column(String(50), nullable=True)  # google, facebook, apple, linkedin, github, discord
    oauth_id = Column(String(255), nullable=True, index=True)  # Unique ID from OAuth provider
    avatar_url = Column(String(512), nullable=True)  # Profile picture from OAuth
    full_name = Column(String(255), nullable=True)  # Full name from OAuth
    
    # Account status
    is_active = Column(Boolean, default=True, nullable=False)
    email_verified = Column(Boolean, default=False, nullable=False)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationships
    analyses = relationship("Analysis", back_populates="user", cascade="all, delete-orphan", lazy="dynamic")
    subscription = relationship("Subscription", back_populates="user", uselist=False, cascade="all, delete-orphan")
    cv_files = relationship("CVFile", back_populates="user", cascade="all, delete-orphan", lazy="dynamic")
    upload_limits = relationship("UploadLimit", back_populates="user", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, oauth={self.oauth_provider})>"
