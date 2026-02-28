import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.routers import auth, analysis, billing

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown."""
    # Startup
    logger.info("Starting up AI Resume Analyzer...")
    try:
        # Create database tables
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Resume Analyzer...")
    engine.dispose()
    logger.info("Database connections closed")


# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="AI-powered resume analysis API using OpenAI GPT models",
    docs_url=f"{settings.API_PREFIX}/docs",
    openapi_url=f"{settings.API_PREFIX}/openapi.json",
    redoc_url=f"{settings.API_PREFIX}/redoc",
    lifespan=lifespan
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["*"],
)


# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors."""
    logger.warning(f"Validation error on {request.url}: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "body": exc.body
        }
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """Handle database errors."""
    logger.error(f"Database error on {request.url}: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Database error occurred"}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle all other exceptions."""
    logger.error(f"Unhandled exception on {request.url}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


# Include routers
app.include_router(
    auth.router,
    prefix=f"{settings.API_PREFIX}/auth",
    tags=["Authentication"]
)

app.include_router(
    analysis.router,
    prefix=f"{settings.API_PREFIX}/resume",
    tags=["Resume Analysis"]
)

app.include_router(
    billing.router,
    prefix=f"{settings.API_PREFIX}/billing",
    tags=["Billing"]
)


@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to AI Resume Analyzer API",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "docs": f"{settings.API_PREFIX}/docs",
        "redoc": f"{settings.API_PREFIX}/redoc"
    }


@app.get("/health")
def health_check():
    """Health check endpoint for monitoring."""
    try:
        # Test database connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "version": settings.VERSION,
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "version": settings.VERSION,
                "database": "disconnected",
                "error": str(e)
            }
        )


@app.get(f"{settings.API_PREFIX}/info")
def api_info():
    """Get API information and available endpoints."""
    return {
        "name": settings.APP_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "endpoints": {
            "auth": {
                "register": f"{settings.API_PREFIX}/auth/register",
                "login": f"{settings.API_PREFIX}/auth/login",
                "oauth2_login": f"{settings.API_PREFIX}/auth/login/form"
            },
            "resume": {
                "analyze": f"{settings.API_PREFIX}/resume/analyze",
                "list_analyses": f"{settings.API_PREFIX}/resume/analyses",
                "get_analysis": f"{settings.API_PREFIX}/resume/analyses/{{id}}",
                "delete_analysis": f"{settings.API_PREFIX}/resume/analyses/{{id}}",
                "share_analysis": f"{settings.API_PREFIX}/resume/analyses/{{id}}/share",
                "shared_analysis": f"{settings.API_PREFIX}/resume/shared/{{token}}"
            },
            "docs": f"{settings.API_PREFIX}/docs"
        },
        "billing": {
            "subscription": f"{settings.API_PREFIX}/billing/subscription",
            "checkout_session": f"{settings.API_PREFIX}/billing/checkout-session",
            "stripe_webhook": f"{settings.API_PREFIX}/billing/webhook"
        }
    }
