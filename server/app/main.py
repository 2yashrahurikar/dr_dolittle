"""
FastAPI application entry point
"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.core.config import settings
from app.core.database import connect_db, close_db
from app.core.logging_config import setup_logging, get_logger
from app.middleware.cors import setup_cors
from app.middleware.error_handler import (
    validation_exception_handler,
    http_exception_handler,
    general_exception_handler
)
from app.middleware.request_logger import RequestLoggingMiddleware
from app.api.routes import auth
# TODO: Re-enable chat and RAG modules when needed
# from app.api.routes import chat, rag
# Qdrant disabled - uncomment when needed
# from app.qdrant.client import connect_qdrant, close_qdrant

# Setup logging first
logger = setup_logging()

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Medical Test Preparation Platform API",
    debug=settings.DEBUG,
)

# Add request logging middleware
app.add_middleware(RequestLoggingMiddleware)

# Add exception handlers
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Setup CORS
setup_cors(app)

# Include routers
app.include_router(auth.router, prefix=settings.API_V1_STR)

# TODO: Re-enable chat and RAG routers when needed
# Temporarily disabled to focus on test management module
# app.include_router(chat.router, prefix=settings.API_V1_STR)
# app.include_router(rag.router, prefix=settings.API_V1_STR)

# Medical Prep routes
from app.api.routes.medical_prep import tests_router, scenarios_router, cases_router, sessions_router, dialogue_router, disclosure_router, evaluation_router
app.include_router(tests_router, prefix=settings.API_V1_STR)
app.include_router(scenarios_router, prefix=settings.API_V1_STR)
app.include_router(cases_router, prefix=settings.API_V1_STR)
app.include_router(sessions_router, prefix=settings.API_V1_STR)
app.include_router(dialogue_router, prefix=settings.API_V1_STR)
app.include_router(disclosure_router, prefix=settings.API_V1_STR)
app.include_router(evaluation_router, prefix=settings.API_V1_STR)

# Admin routes
from app.api.routes import users
app.include_router(users.router, prefix=settings.API_V1_STR)


@app.on_event("startup")
async def startup_event():
    """Startup event: connect to database and Qdrant"""
    logger.info("Starting up application...")
    try:
        await connect_db()
        # Qdrant disabled - uncomment when needed
        # await connect_qdrant()
        logger.info("Application started successfully")
    except Exception as e:
        logger.error(f"Failed to start application: {e}", exc_info=True)
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event: close database and Qdrant connections"""
    logger.info("Shutting down application...")
    await close_db()
    # Qdrant disabled - uncomment when needed
    # await close_qdrant()
    logger.info("Application shut down successfully")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": f"Welcome to {settings.APP_NAME} API",
        "version": "1.0.0",
        "docs": "/docs"
    }

