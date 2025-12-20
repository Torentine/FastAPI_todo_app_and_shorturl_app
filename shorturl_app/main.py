"""
URL Shortener API.

This module defines the FastAPI application and router for the URL shortener service,
including URL creation, redirection, and statistics.
"""
from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, HttpUrl, Field

from .models import URL, get_db, init_db, generate_short_id

# Initialize the database tables
init_db()

# Create FastAPI application
app = FastAPI(
    title="URL Shortener API",
    description="API for shortening URLs and managing redirections",
    version="1.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Create a FastAPI router with a prefix and tags for OpenAPI documentation
router = APIRouter(
    tags=["urls"],
    responses={
        404: {"description": "URL not found"},
        500: {"description": "Internal server error"}
    }
)

class URLShortenRequest(BaseModel):
    """Request model for creating a short URL."""
    url: HttpUrl = Field(..., description="The URL to be shortened")


class URLInfoResponse(BaseModel):
    """Response model for URL information and statistics."""
    id: int
    original_url: str
    short_id: str
    short_url: str
    clicks: int
    created_at: datetime
    last_accessed: Optional[datetime] = None

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "id": 1,
                "original_url": "https://example.com/very/long/url",
                "short_id": "abc123",
                "short_url": "http://localhost:8000/abc123",
                "clicks": 42,
                "created_at": "2023-01-01T12:00:00",
                "last_accessed": "2023-01-02T15:30:00"
            }
        }


@router.post(
    "/shorten",
    response_model=URLInfoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a short URL",
    response_description="The created short URL information"
)
async def create_short_url(
    url_data: URLShortenRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Create a short URL for the provided long URL.
    
    Args:
        url_data (URLShortenRequest): Contains the original URL to be shortened
        request (Request): The incoming request object (used to build the short URL)
        db (Session): Database session dependency
        
    Returns:
        URLInfoResponse: Information about the created short URL
        
    Raises:
        HTTPException: If there's an error creating the short URL
    """
    # Check if the URL already exists in the database
    existing_url = db.query(URL).filter(URL.original_url == str(url_data.url)).first()
    if existing_url:
        # If URL exists, return the existing short URL
        existing_url.short_url = str(request.base_url)[:-1] + f"/{existing_url.short_id}"
        return existing_url
    
    # Generate a unique short ID
    max_attempts = 5
    for _ in range(max_attempts):
        short_id = generate_short_id()
        # Check if the generated short_id already exists
        if not db.query(URL).filter(URL.short_id == short_id).first():
            break
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not generate a unique short ID"
        )
    
    try:
        # Create and save the new URL mapping
        db_url = URL(
            original_url=str(url_data.url),
            short_id=short_id
        )
        db.add(db_url)
        db.commit()
        db.refresh(db_url)
        
        # Set the full short URL for the response
        db_url.short_url = str(request.base_url)[:-1] + f"/{short_id}"
        return db_url
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating short URL: {str(e)}"
        )


@router.get(
    "/{short_id}",
    response_class=RedirectResponse,
    status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    summary="Redirect to original URL",
    description="Redirects to the original URL associated with the short ID",
    responses={
        307: {"description": "Redirect to the original URL"},
        404: {"description": "Short URL not found"}
    }
)
async def redirect_to_url(
    short_id: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Redirect to the original URL associated with the short ID.
    
    Args:
        short_id (str): The short identifier for the URL
        request (Request): The incoming request object
        db (Session): Database session dependency
        
    Returns:
        RedirectResponse: A 307 redirect to the original URL
        
    Raises:
        HTTPException: If the short URL is not found
    """
    # Find the URL in the database
    db_url = db.query(URL).filter(URL.short_id == short_id).first()
    if not db_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short URL '{short_id}' not found"
        )
    
    try:
        # Update statistics
        db_url.clicks += 1
        db_url.last_accessed = datetime.utcnow()
        db.commit()
        
        # Redirect to the original URL
        return db_url.original_url
        
    except Exception as e:
        db.rollback()
        # Even if we can't update stats, still redirect if we found the URL
        return db_url.original_url


@router.get(
    "/stats/{short_id}",
    response_model=URLInfoResponse,
    summary="Get URL statistics",
    description="Retrieve statistics for a short URL",
    responses={
        200: {"description": "URL statistics"},
        404: {"description": "Short URL not found"}
    }
)
async def get_url_stats(
    short_id: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Get statistics for a short URL.
    
    Args:
        short_id (str): The short identifier for the URL
        request (Request): The incoming request object
        db (Session): Database session dependency
        
    Returns:
        URLInfoResponse: Statistics about the short URL
        
    Raises:
        HTTPException: If the short URL is not found
    """
    db_url = db.query(URL).filter(URL.short_id == short_id).first()
    if not db_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short URL '{short_id}' not found"
        )
    
    # Set the full short URL for the response
    db_url.short_url = str(request.base_url)[:-1] + f"/{db_url.short_id}"
    return db_url

# Root endpoint
@app.get("/", include_in_schema=False)
async def root():
    return {
        "service": "URL Shortener Service",
        "status": "running",
        "docs": "/docs"
    }

# Include the router with the /urls prefix
app.include_router(router, prefix="/urls")