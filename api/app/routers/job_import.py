from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.services.web_scraping_service import web_scraping_service
from app.utils.sanitizer import sanitize_url
from app.models.models import User
from pydantic import BaseModel, validator

router = APIRouter()

class ImportFromUrlRequest(BaseModel):
    url: str

    @validator('url')
    def validate_url(cls, v):
        if len(v.strip()) == 0:
            raise ValueError('URL cannot be empty')
        sanitized = sanitize_url(v)
        if not sanitized:
            raise ValueError('Invalid URL format')
        return sanitized

class ImportFromUrlResponse(BaseModel):
    success: bool
    error: str
    title: str
    company: str
    description: str

@router.post("/import-job-from-url", response_model=ImportFromUrlResponse)
def import_job_from_url(
    request: ImportFromUrlRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Import job description from a URL without saving to database.
    This endpoint provides a preview of the scraped content.
    """
    try:
        result = web_scraping_service.extract_job_description(request.url)

        return ImportFromUrlResponse(
            success=result['success'],
            error=result['error'],
            title=result['title'],
            company=result['company'],
            description=result['description']
        )

    except Exception as e:
        return ImportFromUrlResponse(
            success=False,
            error=f"An unexpected error occurred: {str(e)}",
            title="",
            company="",
            description=""
        )