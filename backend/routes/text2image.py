from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import logging
from datetime import datetime

from database import get_db
from models import QueryHistory, SystemLog

logger = logging.getLogger(__name__)
router = APIRouter()

class Text2ImageRequest(BaseModel):
    text: str
    ai_provider: Optional[str] = "default"
    style: Optional[str] = "realistic"
    size: Optional[str] = "1024x1024"

class Text2ImageResponse(BaseModel):
    query_id: int
    status: str
    image_url: Optional[str] = None
    message: str
    processing_time: Optional[float] = None

@router.post("/text2image", response_model=Text2ImageResponse)
async def text_to_image(
    request: Text2ImageRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Convert text description to image using AI models"""
    
    # Create query history record
    query = QueryHistory(
        query_type="text2image",
        input_text=request.text,
        ai_provider=request.ai_provider,
        status="processing"
    )
    db.add(query)
    db.commit()
    db.refresh(query)
    
    try:
        logger.info(f"Starting text2image query {query.id} with provider {request.ai_provider}")
        
        # For now, return a mock response
        processing_time = 2.5
        
        # Update query with result
        query.response = "Mock text2image response"
        query.processing_time = processing_time
        query.status = "completed"
        query.updated_at = datetime.utcnow()
        db.commit()
        
        return Text2ImageResponse(
            query_id=query.id,
            status="success",
            image_url="https://via.placeholder.com/1024x1024",
            message="Image generated successfully (mock)",
            processing_time=processing_time
        )
            
    except Exception as e:
        logger.error(f"Error in text2image query {query.id}: {e}")
        
        # Update query status
        query.status = "error"
        query.response = str(e)
        query.updated_at = datetime.utcnow()
        db.commit()
        
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/text2image/providers")
async def get_available_providers():
    """Get list of available AI providers for text2image"""
    providers = [
        {"name": "openai", "model": "dall-e-3", "available": True},
        {"name": "gemini", "model": "imagen", "available": False}
    ]
    
    return {
        "providers": providers,
        "default": "openai"
    } 