from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
import logging
import os
import uuid
from datetime import datetime

from database import get_db
from models import QueryHistory, QueryResult, SystemLog, FileUpload
from config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()

class KeyFrameResult(BaseModel):
    frame_index: int
    timestamp: float
    video_name: str
    confidence_score: float
    description: str

class VideoKeyFrameResponse(BaseModel):
    query_id: int
    status: str
    keyframes: List[KeyFrameResult]
    message: str
    processing_time: Optional[float] = None

class VideoQAResponse(BaseModel):
    query_id: int
    status: str
    answer: Optional[str] = None
    question: str
    video_name: str
    message: str
    processing_time: Optional[float] = None

@router.post("/video/keyframe", response_model=VideoKeyFrameResponse)
async def find_video_keyframes(
    file: UploadFile = File(...),
    query_text: str = Form(...),
    ai_provider: Optional[str] = Form("default"),
    db: Session = Depends(get_db)
):
    """Find key frames in video based on text query"""
    
    # Validate file type
    if file.content_type not in ["video/mp4", "video/avi", "video/mov", "video/mkv"]:
        raise HTTPException(status_code=400, detail="Unsupported video file type")
    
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
            query_type="video_keyframe",
            input_text=query_text,
            input_file_path=file_path,
            ai_provider=ai_provider,
            status="processing"
        )
        db.add(query)
        db.commit()
        db.refresh(query)
        
        logger.info(f"Starting video keyframe analysis {query.id} for query: {query_text}")
        
        # Log system activity
        system_log = SystemLog(
            level="INFO",
            message=f"Video keyframe analysis started for: {file.filename}",
            component="video_analysis",
            query_id=query.id
        )
        db.add(system_log)
        db.commit()
        
        start_time = datetime.utcnow()
        
        # Mock video processing (replace with actual AI agent call)
        import asyncio
        await asyncio.sleep(3)  # Simulate processing time
        
        # Create mock keyframes results
        keyframes = []
        video_name = os.path.splitext(file.filename)[0]
        
        for i in range(3):  # Mock 3 keyframes
            frame_result = KeyFrameResult(
                frame_index=i * 100 + 50,
                timestamp=i * 10.5,
                video_name=video_name,
                confidence_score=0.85 - (i * 0.1),
                description=f"Frame {i+1}: Relevant content matching '{query_text}'"
            )
            keyframes.append(frame_result)
            
            # Save to database
            query_result = QueryResult(
                query_id=query.id,
                video_name=video_name,
                frame_idx=frame_result.frame_index,
                confidence_score=frame_result.confidence_score,
                ranking=i + 1
            )
            db.add(query_result)
        
        end_time = datetime.utcnow()
        processing_time = (end_time - start_time).total_seconds()
        
        # Update query with result
        query.response = f"Found {len(keyframes)} keyframes"
        query.processing_time = processing_time
        query.status = "completed"
        query.updated_at = end_time
        db.commit()
        
        # Log completion
        system_log = SystemLog(
            level="INFO",
            message=f"Video keyframe analysis {query.id} completed: {len(keyframes)} frames found",
            component="video_analysis",
            query_id=query.id
        )
        db.add(system_log)
        db.commit()
        
        return VideoKeyFrameResponse(
            query_id=query.id,
            status="success",
            keyframes=keyframes,
            message=f"Found {len(keyframes)} relevant keyframes",
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Error in video keyframe analysis: {e}")
        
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
                message=f"Video keyframe analysis {query.id} failed: {str(e)}",
                component="video_analysis",
                query_id=query.id
            )
            db.add(system_log)
            db.commit()
        
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/video/query", response_model=VideoQAResponse)
async def video_qa(
    file: UploadFile = File(...),
    question: str = Form(...),
    ai_provider: Optional[str] = Form("default"),
    db: Session = Depends(get_db)
):
    """Answer questions about video content"""
    
    # Validate file type
    if file.content_type not in ["video/mp4", "video/avi", "video/mov", "video/mkv"]:
        raise HTTPException(status_code=400, detail="Unsupported video file type")
    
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
            query_type="video_qa",
            input_text=question,
            input_file_path=file_path,
            ai_provider=ai_provider,
            status="processing"
        )
        db.add(query)
        db.commit()
        db.refresh(query)
        
        logger.info(f"Starting video Q&A {query.id} for question: {question}")
        
        # Log system activity
        system_log = SystemLog(
            level="INFO",
            message=f"Video Q&A started for: {file.filename}",
            component="video_analysis",
            query_id=query.id
        )
        db.add(system_log)
        db.commit()
        
        start_time = datetime.utcnow()
        
        # Mock video Q&A processing (replace with actual AI agent call)
        import asyncio
        await asyncio.sleep(2.5)  # Simulate processing time
        
        video_name = os.path.splitext(file.filename)[0]
        answer = f"Based on the analysis of {video_name}, the answer to '{question}' is: Mock answer with relevant details about the video content."
        
        end_time = datetime.utcnow()
        processing_time = (end_time - start_time).total_seconds()
        
        # Save result to database
        query_result = QueryResult(
            query_id=query.id,
            video_name=video_name,
            answer=answer,
            confidence_score=0.92,
            ranking=1
        )
        db.add(query_result)
        
        # Update query with result
        query.response = answer
        query.processing_time = processing_time
        query.status = "completed"
        query.updated_at = end_time
        db.commit()
        
        # Log completion
        system_log = SystemLog(
            level="INFO",
            message=f"Video Q&A {query.id} completed successfully",
            component="video_analysis",
            query_id=query.id
        )
        db.add(system_log)
        db.commit()
        
        return VideoQAResponse(
            query_id=query.id,
            status="success",
            answer=answer,
            question=question,
            video_name=video_name,
            message="Video analysis completed successfully",
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Error in video Q&A: {e}")
        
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
                message=f"Video Q&A {query.id} failed: {str(e)}",
                component="video_analysis",
                query_id=query.id
            )
            db.add(system_log)
            db.commit()
        
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/video/providers")
async def get_available_providers():
    """Get list of available AI providers for video analysis"""
    providers = [
        {"name": "gemini", "model": "gemini-pro-vision", "available": True},
        {"name": "openai", "model": "gpt-4-vision", "available": True},
        {"name": "claude", "model": "claude-3-opus", "available": True}
    ]
    
    return {
        "providers": providers,
        "default": "gemini"
    } 