import json
import logging
from io import StringIO
import csv
from typing import Optional
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from fastapi.responses import Response
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.core.security import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.models.analysis import Analysis
from app.models.subscription import Subscription
from app.models.cv_file import UploadLimit, CVFile
from app.schemas.analysis import (
    ResumeAnalysisRequest,
    AnalysisResponse,
    AnalysisListResponse,
    AnalysisFeedback,
    AnalysisListPaginatedResponse,
    ShareLinkResponse,
    PublicAnalysisResponse,
)
from app.services.ai_service import ai_service
from app.utils.file_utils import extract_text_from_file
from app.utils.encryption import encrypt_file_content

router = APIRouter()
logger = logging.getLogger(__name__)


def _is_user_premium(db: Session, user_id: int) -> bool:
    subscription = db.query(Subscription).filter(Subscription.user_id == user_id).first()
    return bool(subscription and subscription.is_premium)


def _check_upload_limit(db: Session, user_id: int, is_premium: bool) -> None:
    """Check and update upload limits for user.
    
    Args:
        db: Database session
        user_id: User ID
        is_premium: Whether user is premium
        
    Raises:
        HTTPException: If user has exceeded upload limit
    """
    # Premium users have unlimited uploads
    if is_premium:
        return
    
    now = datetime.now(timezone.utc)
    today = now.date()
    
    # Get or create upload limit record
    upload_limit = db.query(UploadLimit).filter(
        UploadLimit.user_id == user_id
    ).first()
    
    if not upload_limit:
        # Create new upload limit record
        upload_limit = UploadLimit(
            user_id=user_id,
            uploads_today=0,
            last_upload_date=now,
            daily_limit=10
        )
        db.add(upload_limit)
    else:
        # Reset counter if new day
        last_upload_day = upload_limit.last_upload_date.date() if upload_limit.last_upload_date else None
        if last_upload_day is None or last_upload_day < today:
            upload_limit.uploads_today = 0
            upload_limit.last_upload_date = now
    
    # Check if limit exceeded
    if upload_limit.uploads_today >= upload_limit.daily_limit:
        logger.warning(f"User {user_id} exceeded daily upload limit")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily upload limit ({upload_limit.daily_limit}) exceeded. Upgrade to Premium for unlimited uploads."
        )
    
    # Increment counter
    upload_limit.uploads_today += 1
    db.commit()


@router.post("/analyze", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
def analyze_resume(
    request: ResumeAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze a resume using AI.
    
    Requires authentication.
    
    Args:
        request: Resume analysis request with resume text
        current_user: Authenticated user
        db: Database session
        
    Returns:
        AnalysisResponse: Analysis results with score and feedback
        
    Raises:
        HTTPException: If analysis fails or database error occurs
    """
    logger.info(f"Starting resume analysis for user: {current_user.email}")
    
    try:
        # Check upload limits
        is_premium = _is_user_premium(db, current_user.id)
        _check_upload_limit(db, current_user.id, is_premium)
        
        # Call AI service to analyze resume
        analysis_result = ai_service.analyze_resume(request.resume_text, request.job_description)
        
        # Prepare feedback JSON
        feedback_data = analysis_result
        
        # Save analysis to database
        new_analysis = Analysis(
            user_id=current_user.id,
            resume_text=request.resume_text,
            score=analysis_result["score"],
            feedback=json.dumps(feedback_data)
        )
        
        db.add(new_analysis)
        db.commit()
        db.refresh(new_analysis)
        
        logger.info(f"Resume analysis completed for user {current_user.email}, score: {analysis_result['score']}")
        
        # Prepare response
        return AnalysisResponse(
            id=new_analysis.id,
            user_id=new_analysis.user_id,
            resume_text=new_analysis.resume_text,
            score=new_analysis.score,
            feedback=AnalysisFeedback(**json.loads(new_analysis.feedback)),
            created_at=new_analysis.created_at
        )
        
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error during analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error saving analysis to database"
        )
    except ValueError as e:
        db.rollback()
        logger.error(f"Validation error during analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Error analyzing resume: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing resume: {str(e)}"
        )


@router.post("/analyze-file", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_resume_file(
    file: UploadFile = File(...),
    job_description: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze a resume from an uploaded file (PDF, DOCX, TXT).
    
    Requires authentication.
    
    Args:
        file: Uploaded resume file
        current_user: Authenticated user
        db: Database session
        
    Returns:
        AnalysisResponse: Analysis results with score and feedback
        
    Raises:
        HTTPException: If file processing fails or analysis fails
    """
    logger.info(f"Starting file-based resume analysis for user: {current_user.email}, file: {file.filename}")
    
    try:
        # Check upload limits
        is_premium = _is_user_premium(db, current_user.id)
        _check_upload_limit(db, current_user.id, is_premium)
        
        # Validate file size (max 10MB)
        MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
        file_content = await file.read()
        
        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size exceeds 10MB limit"
            )
        
        if len(file_content) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Empty file uploaded"
            )
        
        # Extract text from file
        try:
            resume_text = extract_text_from_file(file_content, file.filename)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        
        # Encrypt and store uploaded CV file
        encrypted_content, key_id = encrypt_file_content(file_content, current_user.id)
        extension = file.filename.rsplit('.', 1)[-1].lower() if file.filename and '.' in file.filename else "txt"
        stored_filename = f"user_{current_user.id}_{int(datetime.now(timezone.utc).timestamp())}.{extension}"

        cv_file = CVFile(
            user_id=current_user.id,
            filename=stored_filename,
            original_filename=file.filename or "resume",
            file_size=len(file_content),
            file_type=extension,
            encrypted_content=encrypted_content,
            encryption_key_id=key_id,
            extracted_text=resume_text,
        )
        db.add(cv_file)

        # Call AI service to analyze resume
        analysis_result = ai_service.analyze_resume(resume_text, job_description)
        
        # Prepare feedback JSON
        feedback_data = analysis_result
        
        # Save analysis to database
        new_analysis = Analysis(
            user_id=current_user.id,
            resume_text=resume_text,
            score=analysis_result["score"],
            feedback=json.dumps(feedback_data)
        )
        
        db.add(new_analysis)
        db.commit()
        db.refresh(new_analysis)
        
        logger.info(f"File-based resume analysis completed for user {current_user.email}, score: {analysis_result['score']}")
        
        # Prepare response
        return AnalysisResponse(
            id=new_analysis.id,
            user_id=new_analysis.user_id,
            resume_text=new_analysis.resume_text,
            score=new_analysis.score,
            feedback=AnalysisFeedback(**json.loads(new_analysis.feedback)),
            created_at=new_analysis.created_at
        )
        
    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error during file analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error saving analysis to database"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Error analyzing resume file: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing resume file: {str(e)}"
        )


@router.get("/analyses", response_model=AnalysisListPaginatedResponse)
def get_user_analyses(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("date_desc", description="Sort by: date_asc, date_desc, score_asc, score_desc"),
    min_score: Optional[int] = Query(None, ge=0, le=100, description="Minimum score filter"),
    max_score: Optional[int] = Query(None, ge=0, le=100, description="Maximum score filter"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get paginated analyses for the authenticated user with sorting and filtering.
    
    Args:
        page: Page number (1-indexed)
        limit: Items per page (1-100)
        sort_by: Sort field (date_asc, date_desc, score_asc, score_desc)
        min_score: Minimum score filter (0-100)
        max_score: Maximum score filter (0-100)
        current_user: Authenticated user
        db: Database session
        
    Returns:
        AnalysisListPaginatedResponse: Paginated list of analyses
    """
    try:
        is_premium = _is_user_premium(db, current_user.id)

        valid_sort_options = {"date_asc", "date_desc", "score_asc", "score_desc"}
        if sort_by not in valid_sort_options:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid sort_by value. Allowed: {', '.join(sorted(valid_sort_options))}"
            )

        if min_score is not None and max_score is not None and min_score > max_score:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="min_score cannot be greater than max_score"
            )

        # Start with base query
        query = db.query(Analysis).filter(Analysis.user_id == current_user.id)

        # Free users get limited history access
        if not is_premium:
            if page > 1:
                raise HTTPException(
                    status_code=status.HTTP_402_PAYMENT_REQUIRED,
                    detail="Upgrade to premium to access full analysis history"
                )
            limit = min(limit, 5)
        
        # Apply score filters
        if min_score is not None:
            query = query.filter(Analysis.score >= min_score)
        if max_score is not None:
            query = query.filter(Analysis.score <= max_score)
        
        # Get total count before pagination
        total = query.count()
        
        # Apply sorting
        if sort_by == "date_asc":
            query = query.order_by(Analysis.created_at.asc())
        elif sort_by == "score_asc":
            query = query.order_by(Analysis.score.asc())
        elif sort_by == "score_desc":
            query = query.order_by(Analysis.score.desc())
        else:  # date_desc (default)
            query = query.order_by(Analysis.created_at.desc())
        
        # Apply pagination
        skip = (page - 1) * limit
        analyses = query.offset(skip).limit(limit).all()

        list_items = [
            AnalysisListResponse(
                id=analysis.id,
                score=analysis.score,
                resume_preview=(analysis.resume_text[:180] + "...") if len(analysis.resume_text) > 180 else analysis.resume_text,
                created_at=analysis.created_at,
            )
            for analysis in analyses
        ]
        
        # Calculate pages
        pages = (total + limit - 1) // limit  # Ceiling division
        
        logger.info(f"Retrieved page {page} of analyses for user: {current_user.email}")
        return AnalysisListPaginatedResponse(
            items=list_items,
            total=total,
            page=page,
            limit=limit,
            pages=pages
        )
        
    except SQLAlchemyError as e:
        logger.error(f"Database error retrieving analyses: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving analyses"
        )


@router.get("/analyses/{analysis_id}/export")
def export_analysis(
    analysis_id: int,
    format: str = Query("json", pattern="^(json|csv)$", description="Export format: json or csv"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export a specific analysis in JSON or CSV format."""
    if not _is_user_premium(db, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Export is available on premium plan only"
        )

    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found"
        )

    if analysis.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to export this analysis"
        )

    feedback = json.loads(analysis.feedback)
    payload = {
        "id": analysis.id,
        "user_id": analysis.user_id,
        "score": analysis.score,
        "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
        "resume_text": analysis.resume_text,
        "feedback": feedback,
    }

    if format == "json":
        return Response(
            content=json.dumps(payload, ensure_ascii=False, indent=2),
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename=analysis-{analysis_id}.json"
            },
        )

    csv_buffer = StringIO()
    writer = csv.writer(csv_buffer)
    score_breakdown = feedback.get("score_breakdown", {})
    writer.writerow([
        "id",
        "score",
        "relevance",
        "completeness",
        "readability",
        "created_at",
        "strengths",
        "weaknesses",
        "suggestions",
    ])
    writer.writerow([
        analysis.id,
        analysis.score,
        score_breakdown.get("relevance", ""),
        score_breakdown.get("completeness", ""),
        score_breakdown.get("readability", ""),
        analysis.created_at.isoformat() if analysis.created_at else "",
        " | ".join(feedback.get("strengths", [])),
        " | ".join(feedback.get("weaknesses", [])),
        " | ".join(feedback.get("suggestions", [])),
    ])

    return Response(
        content=csv_buffer.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=analysis-{analysis_id}.csv"},
    )


@router.post("/analyses/{analysis_id}/share", response_model=ShareLinkResponse)
def create_share_link(
    analysis_id: int,
    expires_hours: int = Query(72, ge=1, le=168, description="Share link expiration in hours"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a secure, expiring share link for an analysis."""
    if not _is_user_premium(db, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Sharing is available on premium plan only"
        )

    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found"
        )

    if analysis.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to share this analysis"
        )

    expires_at = datetime.now(timezone.utc) + timedelta(hours=expires_hours)
    token_payload = {
        "analysis_id": analysis.id,
        "purpose": "analysis_share",
        "exp": expires_at,
    }
    token = jwt.encode(token_payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    share_url = f"{settings.FRONTEND_URL}/shared/{token}"

    return ShareLinkResponse(
        token=token,
        share_url=share_url,
        expires_at=expires_at,
    )


@router.get("/shared/{share_token}", response_model=PublicAnalysisResponse)
def get_shared_analysis(
    share_token: str,
    db: Session = Depends(get_db)
):
    """Get analysis data through a valid public share token."""
    try:
        payload = jwt.decode(share_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("purpose") != "analysis_share":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid share token"
            )

        analysis_id = payload.get("analysis_id")
        if not analysis_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid share token payload"
            )

        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Shared analysis not found"
            )

        return PublicAnalysisResponse(
            id=analysis.id,
            resume_text=analysis.resume_text,
            score=analysis.score,
            feedback=AnalysisFeedback(**json.loads(analysis.feedback)),
            created_at=analysis.created_at,
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired share token"
        )


@router.get("/analyses/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific analysis by ID.
    
    Only the owner can access their analysis.
    
    Args:
        analysis_id: ID of the analysis to retrieve
        current_user: Authenticated user
        db: Database session
        
    Returns:
        AnalysisResponse: Detailed analysis data
        
    Raises:
        HTTPException: If analysis not found or user not authorized
    """
    try:
        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
        
        if not analysis:
            logger.warning(f"Analysis {analysis_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found"
            )
        
        # Check if the analysis belongs to the current user
        if analysis.user_id != current_user.id:
            logger.warning(f"User {current_user.email} attempted to access analysis {analysis_id} belonging to another user")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to access this analysis"
            )
        
        return AnalysisResponse(
            id=analysis.id,
            user_id=analysis.user_id,
            resume_text=analysis.resume_text,
            score=analysis.score,
            feedback=AnalysisFeedback(**json.loads(analysis.feedback)),
            created_at=analysis.created_at
        )
        
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Database error retrieving analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving analysis"
        )
    except Exception as e:
        logger.error(f"Error parsing analysis data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing analysis data"
        )


@router.delete("/analyses/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a specific analysis by ID.
    
    Only the owner can delete their analysis.
    
    Args:
        analysis_id: ID of the analysis to delete
        current_user: Authenticated user
        db: Database session
        
    Returns:
        None: Returns 204 No Content on success
        
    Raises:
        HTTPException: If analysis not found or user not authorized
    """
    try:
        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
        
        if not analysis:
            logger.warning(f"Analysis {analysis_id} not found for deletion")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found"
            )
        
        # Check if the analysis belongs to the current user
        if analysis.user_id != current_user.id:
            logger.warning(f"User {current_user.email} attempted to delete analysis {analysis_id} belonging to another user")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this analysis"
            )
        
        db.delete(analysis)
        db.commit()
        
        logger.info(f"Analysis {analysis_id} deleted by user {current_user.email}")
        return None
        
    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error deleting analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting analysis"
        )
