"""
FastAPI exception handlers for standardized error responses.
"""

import logging
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from .exceptions import AppException

logger = logging.getLogger(__name__)


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Handle custom application exceptions"""
    logger.warning(f"Application error: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle generic HTTP exceptions with consistent format"""
    # If detail is already a dict (from our custom exceptions), use it as-is
    if isinstance(exc.detail, dict):
        content = exc.detail
    else:
        # Convert string details to consistent format
        content = {"message": str(exc.detail)}
    
    logger.warning(f"HTTP error {exc.status_code}: {content}")
    return JSONResponse(
        status_code=exc.status_code,
        content=content
    )


async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """Handle SQLAlchemy database errors"""
    logger.error(f"Database error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "message": "Database operation failed",
            "details": "Please try again later"
        }
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions"""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal server error",
            "details": "An unexpected error occurred"
        }
    )