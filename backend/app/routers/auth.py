from datetime import timedelta
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import func, case, and_
from datetime import datetime, timezone
import secrets

from app.core.config import settings
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    get_current_user,
)
from app.db.session import get_db
from app.models.user import User
from app.models.analysis import Analysis
from app.models.subscription import Subscription
from app.models.cv_file import CVFile, UploadLimit
from app.schemas.user import UserCreate, UserResponse, Token, UserLogin, UserStatsResponse, UserUpdateRequest
from app.services.oauth_service import oauth_service
from app.core.oauth import get_configured_providers

router = APIRouter()
logger = logging.getLogger(__name__)

_LOGIN_ATTEMPTS: dict[str, dict[str, datetime | int]] = {}
_MAX_LOGIN_ATTEMPTS_ENTRIES = 10000  # Prevent unbounded growth


def _get_login_attempt_key(email: str, request: Request) -> str:
    client_ip = request.client.host if request.client else "unknown"
    return f"{client_ip}:{email.lower()}"


def _cleanup_login_attempts(now: datetime) -> None:
    """Clean up expired login attempt records and enforce max size limit."""
    expired_keys = []
    for key, state in _LOGIN_ATTEMPTS.items():
        blocked_until = state.get("blocked_until")
        last_attempt = state.get("last_attempt")
        if isinstance(blocked_until, datetime) and blocked_until < now and isinstance(last_attempt, datetime):
            if (now - last_attempt).total_seconds() > 3600:
                expired_keys.append(key)
    
    # Remove expired entries
    for key in expired_keys:
        _LOGIN_ATTEMPTS.pop(key, None)
    
    # If dict still too large, remove oldest entries
    if len(_LOGIN_ATTEMPTS) > _MAX_LOGIN_ATTEMPTS_ENTRIES:
        # Sort by last_attempt and remove oldest 20%
        sorted_keys = sorted(
            _LOGIN_ATTEMPTS.items(),
            key=lambda x: x[1].get("last_attempt", now),
            reverse=True
        )
        keys_to_remove = len(_LOGIN_ATTEMPTS) - int(_MAX_LOGIN_ATTEMPTS_ENTRIES * 0.8)
        for key, _ in sorted_keys[-keys_to_remove:]:
            _LOGIN_ATTEMPTS.pop(key, None)


def _ensure_not_rate_limited(email: str, request: Request) -> None:
    now = datetime.now(timezone.utc)
    _cleanup_login_attempts(now)
    key = _get_login_attempt_key(email, request)
    state = _LOGIN_ATTEMPTS.get(key)
    if not state:
        return

    blocked_until = state.get("blocked_until")
    if isinstance(blocked_until, datetime) and blocked_until > now:
        retry_in = int((blocked_until - now).total_seconds() // 60) + 1
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many failed login attempts. Try again in {retry_in} minute(s)."
        )


def _register_login_failure(email: str, request: Request) -> None:
    now = datetime.now(timezone.utc)
    key = _get_login_attempt_key(email, request)
    state = _LOGIN_ATTEMPTS.get(key, {"count": 0, "last_attempt": now, "blocked_until": None})
    count = int(state.get("count", 0)) + 1
    blocked_until = None
    if count >= settings.LOGIN_MAX_ATTEMPTS:
        blocked_until = now + timedelta(minutes=settings.LOGIN_LOCKOUT_MINUTES)
    _LOGIN_ATTEMPTS[key] = {
        "count": count,
        "last_attempt": now,
        "blocked_until": blocked_until,
    }


def _register_login_success(email: str, request: Request) -> None:
    key = _get_login_attempt_key(email, request)
    _LOGIN_ATTEMPTS.pop(key, None)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user.
    
    Args:
        user_data: User registration data
        db: Database session
        
    Returns:
        UserResponse: Created user data
        
    Raises:
        HTTPException: If email already exists or database error occurs
    """
    try:
        normalized_email = user_data.email.strip().lower()

        # Check if user already exists
        existing_user = db.query(User).filter(User.email == normalized_email).first()
        if existing_user:
            logger.warning(f"Registration attempt with existing email: {normalized_email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create new user
        hashed_password = get_password_hash(user_data.password)
        new_user = User(
            email=normalized_email,
            hashed_password=hashed_password,
            full_name=user_data.full_name,
            is_active=True,
            email_verified=False,
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        logger.info(f"New user registered: {new_user.email}")

        return UserResponse(
            id=new_user.id,
            email=new_user.email,
            created_at=new_user.created_at,
            is_premium=False,
            subscription_plan="free",
            full_name=new_user.full_name,
            avatar_url=new_user.avatar_url,
            oauth_provider=new_user.oauth_provider,
            email_verified=new_user.email_verified,
            is_active=new_user.is_active,
        )
        
    except HTTPException:
        db.rollback()
        raise
    except ValueError as e:
        db.rollback()
        logger.warning(f"Validation error during registration: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error during registration: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating user"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error during registration: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/login", response_model=Token)
def login(
    user_credentials: UserLogin,
    request: Request,
    db: Session = Depends(get_db)
):
    """Login and get access token.
    
    Args:
        user_credentials: User login credentials
        db: Database session
        
    Returns:
        Token: Access token and type
        
    Raises:
        HTTPException: If credentials are invalid
    """
    try:
        _ensure_not_rate_limited(user_credentials.email, request)

        # Find user
        user = db.query(User).filter(User.email == user_credentials.email).first()
        
        if not user:
            _register_login_failure(user_credentials.email, request)
            logger.warning(f"Failed login attempt for non-existent email: {user_credentials.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Check if OAuth-only user
        if not user.hashed_password:
            _register_login_failure(user_credentials.email, request)
            logger.warning(f"Password login attempted for OAuth-only user: {user_credentials.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"This account uses {user.oauth_provider} login. Please use OAuth to sign in.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            logger.warning(f"Inactive user login attempt: {user_credentials.email}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive",
            )
        
        if not verify_password(user_credentials.password, user.hashed_password):
            _register_login_failure(user_credentials.email, request)
            logger.warning(f"Failed login attempt (wrong password) for email: {user_credentials.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create access token
        if user_credentials.remember_me:
            access_token_expires = timedelta(days=settings.REMEMBER_ME_EXPIRE_DAYS)
        else:
            access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

        access_token = create_access_token(
            data={"sub": user.email},
            expires_delta=access_token_expires
        )

        _register_login_success(user_credentials.email, request)
        
        logger.info(f"User logged in: {user.email}")
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during login: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login error"
        )


@router.post("/login/form", response_model=Token)
def login_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    request: Request = None,
    db: Session = Depends(get_db)
):
    """Login using OAuth2 password flow (for API docs).
    
    This endpoint uses the OAuth2 password flow which is required
    for the automatic authentication UI in FastAPI docs.
    
    Args:
        form_data: OAuth2 form data
        db: Database session
        
    Returns:
        Token: Access token and type
        
    Raises:
        HTTPException: If credentials are invalid
    """
    try:
        if request is not None:
            _ensure_not_rate_limited(form_data.username, request)

        # Find user (username field contains email)
        user = db.query(User).filter(User.email == form_data.username).first()
        
        if not user:
            if request is not None:
                _register_login_failure(form_data.username, request)
            logger.warning(f"Failed OAuth2 login attempt for non-existent email: {form_data.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Check if OAuth-only user
        if not user.hashed_password:
            if request is not None:
                _register_login_failure(form_data.username, request)
            logger.warning(f"OAuth2 password login attempted for OAuth-only user: {form_data.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"This account uses {user.oauth_provider} login. Please use OAuth to sign in.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            logger.warning(f"Inactive OAuth2 login attempt: {form_data.username}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive"
            )
        
        if not verify_password(form_data.password, user.hashed_password):
            if request is not None:
                _register_login_failure(form_data.username, request)
            logger.warning(f"Failed OAuth2 login attempt (wrong password) for email: {form_data.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create access token
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.email},
            expires_delta=access_token_expires
        )

        if request is not None:
            _register_login_success(form_data.username, request)
        
        logger.info(f"User logged in via OAuth2: {user.email}")
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during OAuth2 login: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login error"
        )


@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current authenticated user information.
    
    Args:
        current_user: Authenticated user from JWT token
        
    Returns:
        UserResponse: Current user's information
    """
    logger.info(f"Fetching user info for: {current_user.email}")
    subscription = db.query(Subscription).filter(Subscription.user_id == current_user.id).first()
    is_premium = bool(subscription and subscription.is_premium)
    plan = subscription.plan if subscription else "free"

    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        created_at=current_user.created_at,
        is_premium=is_premium,
        subscription_plan=plan,
        full_name=current_user.full_name,
        avatar_url=current_user.avatar_url,
        oauth_provider=current_user.oauth_provider,
        email_verified=current_user.email_verified,
        is_active=current_user.is_active,
    )


@router.put("/me", response_model=UserResponse)
def update_current_user(
    payload: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user email and/or password."""
    try:
        if payload.email and payload.email != current_user.email:
            exists = db.query(User).filter(User.email == payload.email).first()
            if exists:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
            current_user.email = payload.email

        if payload.new_password:
            if not payload.current_password:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Current password is required to set a new password"
                )
            
            # Check if OAuth-only user
            if not current_user.hashed_password:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot set password for OAuth-only account. This account uses {current_user.oauth_provider} login."
                )
            
            if not verify_password(payload.current_password, current_user.hashed_password):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Current password is incorrect"
                )
            current_user.hashed_password = get_password_hash(payload.new_password)

        db.add(current_user)
        db.commit()
        db.refresh(current_user)

        subscription = db.query(Subscription).filter(Subscription.user_id == current_user.id).first()
        is_premium = bool(subscription and subscription.is_premium)
        plan = subscription.plan if subscription else "free"

        return UserResponse(
            id=current_user.id,
            email=current_user.email,
            created_at=current_user.created_at,
            is_premium=is_premium,
            subscription_plan=plan,
            full_name=current_user.full_name,
            avatar_url=current_user.avatar_url,
            oauth_provider=current_user.oauth_provider,
            email_verified=current_user.email_verified,
            is_active=current_user.is_active,
        )
    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        logger.error("Error updating user profile: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update account settings"
        )


@router.get("/stats", response_model=UserStatsResponse)
def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get statistics for the authenticated user.
    
    Args:
        current_user: Authenticated user
        db: Database session
        
    Returns:
        UserStatsResponse: User statistics
    """
    try:
        # Get total analyses count
        total_analyses = db.query(func.count(Analysis.id)).filter(
            Analysis.user_id == current_user.id
        ).scalar() or 0
        
        # Get average score
        avg_score = db.query(func.avg(Analysis.score)).filter(
            Analysis.user_id == current_user.id
        ).scalar()
        
        # Get total characters analyzed
        total_chars = db.query(func.sum(func.length(Analysis.resume_text))).filter(
            Analysis.user_id == current_user.id
        ).scalar() or 0
        
        # Get first and latest analysis dates (aggregate query)
        first_date, latest_date = db.query(
            func.min(Analysis.created_at),
            func.max(Analysis.created_at)
        ).filter(Analysis.user_id == current_user.id).first()
        
        # Get this month's analyses
        now = datetime.now(timezone.utc)
        first_day_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        month_analyses = db.query(func.count(Analysis.id)).filter(
            Analysis.user_id == current_user.id,
            Analysis.created_at >= first_day_of_month
        ).scalar() or 0

        # Score distribution for dashboard charts
        distribution_row = db.query(
            func.sum(case((Analysis.score < 50, 1), else_=0)).label("needs_work"),
            func.sum(case((and_(Analysis.score >= 50, Analysis.score < 70), 1), else_=0)).label("average"),
            func.sum(case((and_(Analysis.score >= 70, Analysis.score < 85), 1), else_=0)).label("good"),
            func.sum(case((Analysis.score >= 85, 1), else_=0)).label("excellent"),
        ).filter(Analysis.user_id == current_user.id).first()

        score_distribution = {
            "needs_work": int(distribution_row.needs_work or 0),
            "average": int(distribution_row.average or 0),
            "good": int(distribution_row.good or 0),
            "excellent": int(distribution_row.excellent or 0),
        }
        
        logger.info(f"Retrieved stats for user: {current_user.email}")
        return UserStatsResponse(
            total_analyses=total_analyses,
            average_score=round(avg_score, 2) if avg_score else None,
            total_characters_analyzed=total_chars,
            first_analysis_date=first_date,
            latest_analysis_date=latest_date,
            analyses_this_month=month_analyses,
            score_distribution=score_distribution,
        )
        
    except Exception as e:
        logger.error(f"Error retrieving user stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving statistics"
        )


@router.get("/oauth/providers")
def get_oauth_providers():
    """Get list of all OAuth providers with configuration status.
    
    Returns:
        dict: List of all OAuth provider names and their configuration status
    """
    from app.core.oauth import OAUTH_PROVIDERS, is_provider_configured
    
    # Return all providers, not just configured ones
    all_providers = list(OAUTH_PROVIDERS.keys())
    configured_providers = get_configured_providers()
    
    providers_info = [
        {
            "name": provider,
            "configured": provider in configured_providers
        }
        for provider in all_providers
    ]
    
    logger.info(f"All OAuth providers: {all_providers}, Configured: {configured_providers}")
    return {
        "providers": all_providers,  # Return all providers for frontend buttons
        "details": providers_info
    }


@router.get("/oauth/{provider}")
async def oauth_login(provider: str):
    """Initiate OAuth login flow.
    
    Args:
        provider: OAuth provider name (google, facebook, etc.)
        
    Returns:
        RedirectResponse: Redirect to OAuth provider authorization page
        
    Raises:
        HTTPException: If provider not configured
    """
    try:
        # Generate CSRF token
        state = secrets.token_urlsafe(32)
        
        # Get authorization URL
        auth_url = oauth_service.get_authorization_url(provider, state)
        
        # Store state in session/database for CSRF validation
        # For now, we'll pass it through the OAuth flow
        
        logger.info(f"Initiating OAuth login with {provider}")
        return RedirectResponse(url=auth_url)
        
    except ValueError as e:
        logger.error(f"OAuth provider error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error initiating OAuth login: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OAuth login error"
        )


@router.get("/oauth/{provider}/callback")
async def oauth_callback(
    provider: str,
    code: str = Query(...),
    state: str = Query(None),
    db: Session = Depends(get_db)
):
    """Handle OAuth provider callback.
    
    Args:
        provider: OAuth provider name
        code: Authorization code from provider
        state: CSRF token
        db: Database session
        
    Returns:
        RedirectResponse: Redirect to frontend with access token
        
    Raises:
        HTTPException: If OAuth flow fails
    """
    try:
        # Note: State token validation requires session storage for CSRF protection.
        # Currently state is passed through OAuth flow but not persisted.
        # For production, implement state token validation with session/cache storage.
        if not state:
            logger.warning(f"OAuth callback received without state parameter for {provider}")
        
        # Exchange code for access token
        token_response = await oauth_service.exchange_code_for_token(provider, code)
        access_token = token_response.get("access_token")
        
        if not access_token:
            raise ValueError("No access token in response")
        
        # Get user info from provider
        user_info = await oauth_service.get_user_info(provider, access_token)
        
        # Authenticate or create user
        user = await oauth_service.authenticate_or_create_user(
            db=db,
            provider=provider,
            oauth_id=user_info["oauth_id"],
            email=user_info.get("email"),
            full_name=user_info.get("full_name"),
            avatar_url=user_info.get("avatar_url")
        )
        
        # Create JWT token for our app
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        jwt_token = create_access_token(
            data={"sub": user.email},
            expires_delta=access_token_expires
        )
        
        # Redirect to frontend with token
        frontend_url = f"{settings.FRONTEND_URL}/oauth/callback?token={jwt_token}"
        logger.info(f"OAuth login successful for {user.email}")
        return RedirectResponse(url=frontend_url)
        
    except ValueError as e:
        logger.error(f"OAuth callback error: {str(e)}")
        error_url = f"{settings.FRONTEND_URL}/login?error={str(e)}"
        return RedirectResponse(url=error_url)
    except Exception as e:
        logger.error(f"Error in OAuth callback: {str(e)}")
        error_url = f"{settings.FRONTEND_URL}/login?error=oauth_failed"
        return RedirectResponse(url=error_url)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete the current user's account and all associated data.
    
    This will permanently delete:
    - User account
    - All resume analyses
    - Subscription data
    - CV files
    - Upload limits
    
    Args:
        current_user: Authenticated user
        db: Database session
        
    Returns:
        None (204 No Content)
        
    Raises:
        HTTPException: If deletion fails
    """
    try:
        # Delete all analyses
        db.query(Analysis).filter(Analysis.user_id == current_user.id).delete()
        
        # Delete subscription
        db.query(Subscription).filter(Subscription.user_id == current_user.id).delete()
        
        # Delete CV files
        db.query(CVFile).filter(CVFile.user_id == current_user.id).delete()
        
        # Delete upload limits
        db.query(UploadLimit).filter(UploadLimit.user_id == current_user.id).delete()
        
        # Delete user
        db.delete(current_user)
        
        db.commit()
        
        logger.info(f"Account deleted: {current_user.email}")
        return None
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting account: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting account"
        )
