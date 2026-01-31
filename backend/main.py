"""
Main FastAPI Application

Bootstraps the AITMS Phase-1A API with all routes, middleware, and configuration.
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
import logging

from .config.settings import get_settings
from .infrastructure.database.database import init_db
from .api.routes import incidents, resources, assignments, audit
from .api.schemas.common_schemas import HealthResponse, ErrorResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="""
    AI-Assisted Integrated Traffic Management System - Phase 1A
    
    Government-ready emergency response coordination system with:
    - Clean architecture (Domain, Application, Infrastructure, API layers)
    - Audit-first approach for complete traceability
    - Explicit state machines for predictable behavior
    - Role-based access control (future)
    
    **Note**: This is Phase-1A focusing on core backend foundation.
    Authentication is stubbed for development.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler for unhandled exceptions.
    
    Ensures all errors return consistent JSON responses.
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "InternalError",
            "message": "An unexpected error occurred. Please contact support.",
            "details": None
        }
    )


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    logger.info("Starting AITMS Phase-1A API...")
    
    # Initialize database
    try:
        init_db()
        logger.info("✓ Database initialized")
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {e}")
        raise
    
    logger.info(f"✓ AITMS API started (version {settings.api_version})")
    logger.info(f"  Environment: {settings.environment}")
    logger.info(f"  Database: {settings.database_url}")
    logger.info(f"  Docs: http://localhost:8000/docs")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down AITMS Phase-1A API...")


# Health check endpoint
@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"],
    summary="Health check",
    description="Check if the API is running and healthy."
)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version=settings.api_version,
        timestamp=datetime.utcnow().isoformat() + "Z"
    )


# Root endpoint
@app.get(
    "/",
    tags=["System"],
    summary="API information",
    description="Get basic API information."
)
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.api_title,
        "version": settings.api_version,
        "environment": settings.environment,
        "docs": "/docs",
        "health": "/health"
    }


# Include routers
app.include_router(incidents.router, prefix=settings.api_prefix)
app.include_router(resources.router, prefix=settings.api_prefix)
app.include_router(assignments.router, prefix=settings.api_prefix)
app.include_router(audit.router, prefix=settings.api_prefix)


# Development server entry point
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.log_level.lower()
    )
