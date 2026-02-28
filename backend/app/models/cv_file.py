"""CV File storage model with encryption support."""
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, LargeBinary
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.user import User


class CVFile(Base):
    """Encrypted CV file storage."""
    __tablename__ = "cv_files"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # File metadata
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)  # Size in bytes
    file_type = Column(String(50), nullable=False)  # pdf, docx, txt
    
    # Encrypted content
    encrypted_content = Column(LargeBinary, nullable=False)  # Encrypted file data
    encryption_key_id = Column(String(64), nullable=False)  # Reference to encryption key (hashed user ID)
    
    # Extracted text (for analysis)
    extracted_text = Column(Text, nullable=True)
    
    # Timestamps
    uploaded_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    
    # Relationship
    user = relationship("User", back_populates="cv_files")
    
    def __repr__(self) -> str:
        return f"<CVFile(id={self.id}, user_id={self.user_id}, filename={self.filename})>"


class UploadLimit(Base):
    """Track upload limits per user."""
    __tablename__ = "upload_limits"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    
    # Counters
    uploads_today = Column(Integer, default=0, nullable=False)
    last_upload_date = Column(DateTime(timezone=True), nullable=True)
    
    # Limits (can be customized per user)
    daily_limit = Column(Integer, default=10, nullable=False)  # 10 uploads per day for free users
    
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationship
    user = relationship("User", back_populates="upload_limits")
    
    def __repr__(self) -> str:
        return f"<UploadLimit(user_id={self.user_id}, uploads_today={self.uploads_today}/{self.daily_limit})>"
