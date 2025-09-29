from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.core.exceptions import AppException
from app.core.exception_handlers import (
    app_exception_handler,
    http_exception_handler,
    sqlalchemy_exception_handler,
    general_exception_handler
)
from app.database.database import engine
from app.models import models
from app.routers import (
    users, auth, applications, evaluations, cover_letters, cvs,
    employment_history, skills, certifications, character_strengths,
    values, culture_preferences, career_goals
)

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Applyza API",
    description="AI-powered job application assistant",
    version="0.1.0"
)

# CORS Configuration
# Current: Permissive settings for local development
# Production TODO: Restrict for security before deployment
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"],
    allow_credentials=True,
    # DEVELOPMENT: Allows all methods for flexibility
    # PRODUCTION TODO: Restrict to ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    allow_methods=["*"],
    # DEVELOPMENT: Allows all headers for flexibility
    # PRODUCTION TODO: Restrict to ["Content-Type", "Authorization", "Accept", "Origin", "X-Requested-With"]
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

# Exception handlers
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Core routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(applications.router, prefix="/api/applications", tags=["applications"])
app.include_router(evaluations.router, prefix="/api/evaluations", tags=["evaluations"])
app.include_router(cover_letters.router, prefix="/api/cover-letters", tags=["cover-letters"])
app.include_router(cvs.router, prefix="/api/cvs", tags=["cvs"])

# Experience routers
app.include_router(employment_history.router, prefix="/api/employment-history", tags=["employment-history"])
app.include_router(skills.router, prefix="/api/skills", tags=["skills"])
app.include_router(certifications.router, prefix="/api/certifications", tags=["certifications"])
app.include_router(character_strengths.router, prefix="/api/character-strengths", tags=["character-strengths"])

# Preference routers
app.include_router(values.router, prefix="/api/values", tags=["values"])
app.include_router(culture_preferences.router, prefix="/api/culture-preferences", tags=["culture-preferences"])
app.include_router(career_goals.router, prefix="/api/career-goals", tags=["career-goals"])

@app.get("/")
async def root():
    return {"message": "Applyza API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/debug/llm-test")
async def debug_llm_test():
    """Debug endpoint to test LLM service within web context"""
    from app.services.llm_service import get_llm_service
    import time

    start_time = time.time()
    try:
        llm = get_llm_service()
        result = await llm.generate_content("Hello, respond with: WEB_CONTEXT_TEST_SUCCESS")
        elapsed = time.time() - start_time

        return {
            "success": True,
            "response": result[:100],
            "elapsed_seconds": round(elapsed, 2),
            "configured": llm.is_configured()
        }
    except Exception as e:
        elapsed = time.time() - start_time
        return {
            "success": False,
            "error": str(e),
            "elapsed_seconds": round(elapsed, 2),
            "error_type": type(e).__name__
        }