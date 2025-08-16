from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import logging
import os
import uuid
from datetime import datetime

from database import get_db
from models import QueryHistory, SystemLog, FileUpload
from config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()

class Image2TextResponse(BaseModel):
    query_id: int
    status: str
    description: Optional[str] = None
    message: str
    processing_time: Optional[float] = None

@router.post("/image2text", response_model=Image2TextResponse)
async def image_to_text(
    file: UploadFile = File(...),
    ai_provider: Optional[str] = Form("default"),
    db: Session = Depends(get_db)
):
    """Extract text/description from uploaded image"""
    
    # Validate file type
    if file.content_type not in ["image/jpeg", "image/png", "image/gif", "image/webp"]:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    
    # Create unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.upload_directory, unique_filename)
    
    try:
        # Save uploaded file
        os.makedirs(settings.upload_directory, exist_ok=True)
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Record file upload
        file_upload = FileUpload(
            filename=file.filename,
            file_path=file_path,
            file_type=file.content_type,
            file_size=len(content)
        )
        db.add(file_upload)
        db.commit()
        
        # Create query history record
        query = QueryHistory(
            query_type="image2text",
            input_file_path=file_path,
            ai_provider=ai_provider,
            status="processing"
        )
        db.add(query)
        db.commit()
        db.refresh(query)
        
        logger.info(f"Starting image2text query {query.id} with provider {ai_provider}")
        
        # Log system activity
        system_log = SystemLog(
            level="INFO",
            message=f"Image2Text query started for file: {file.filename}",
            component="image2text",
            query_id=query.id
        )
        db.add(system_log)
        db.commit()
        
        start_time = datetime.utcnow()
        
        # Mock AI processing (replace with actual AI agent call)
        import asyncio
        await asyncio.sleep(1)  # Simulate processing time
        
        description = f"Mock analysis of {file.filename}: This appears to be an image with various elements and details."
        
        end_time = datetime.utcnow()
        processing_time = (end_time - start_time).total_seconds()
        
        # Update query with result
        query.response = description
        query.processing_time = processing_time
        query.status = "completed"
        query.updated_at = end_time
        db.commit()
        
        # Log completion
        system_log = SystemLog(
            level="INFO",
            message=f"Image2Text query {query.id} completed in {processing_time:.2f}s",
            component="image2text",
            query_id=query.id
        )
        db.add(system_log)
        db.commit()
        
        return Image2TextResponse(
            query_id=query.id,
            status="success",
            description=description,
            message="Image analyzed successfully",
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Error in image2text query: {e}")
        
        # Clean up file if query failed
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # Update query status if query was created
        if 'query' in locals():
            query.status = "error"
            query.response = str(e)
            query.updated_at = datetime.utcnow()
            db.commit()
            
            # Log error
            system_log = SystemLog(
                level="ERROR",
                message=f"Image2Text query {query.id} failed: {str(e)}",
                component="image2text",
                query_id=query.id
            )
            db.add(system_log)
            db.commit()
        
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/image2text/providers")
async def get_available_providers():
    """Get list of available AI providers for image2text"""
    providers = [
        {"name": "gemini", "model": "gemini-pro-vision", "available": True},
        {"name": "openai", "model": "gpt-4-vision", "available": True},
        {"name": "claude", "model": "claude-3-opus", "available": True}
    ]
    
    return {
        "providers": providers,
        "default": "gemini"
    } 