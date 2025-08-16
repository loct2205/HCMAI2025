from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
import logging
import os
import uuid
from datetime import datetime

from database import get_db
from models import FileUpload as FileUploadModel, QueryHistory, SystemLog
from config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()

class FileUploadResponse(BaseModel):
    file_id: int
    filename: str
    file_path: str
    file_type: str
    file_size: int
    status: str
    message: str

class FileAnalysisRequest(BaseModel):
    file_id: int
    analysis_type: str  # "analyze", "extract_text", "describe"
    ai_provider: Optional[str] = "default"

class FileAnalysisResponse(BaseModel):
    query_id: int
    file_id: int
    analysis_type: str
    result: str
    status: str
    processing_time: Optional[float] = None

@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload file for analysis"""
    
    # Validate file type
    if file.content_type not in settings.allowed_file_types:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.content_type}")
    
    # Create unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.upload_directory, unique_filename)
    
    try:
        # Save uploaded file
        os.makedirs(settings.upload_directory, exist_ok=True)
        with open(file_path, "wb") as buffer:
            content = await file.read()
            if len(content) > settings.max_file_size:
                raise HTTPException(status_code=413, detail="File too large")
            buffer.write(content)
        
        # Record file upload in database
        file_upload = FileUploadModel(
            filename=file.filename,
            file_path=file_path,
            file_type=file.content_type,
            file_size=len(content)
        )
        db.add(file_upload)
        db.commit()
        db.refresh(file_upload)
        
        logger.info(f"File uploaded successfully: {file.filename} (ID: {file_upload.id})")
        
        # Log system activity
        system_log = SystemLog(
            level="INFO",
            message=f"File uploaded: {file.filename} ({len(content)} bytes)",
            component="file_upload"
        )
        db.add(system_log)
        db.commit()
        
        return FileUploadResponse(
            file_id=file_upload.id,
            filename=file.filename,
            file_path=file_path,
            file_type=file.content_type,
            file_size=len(content),
            status="success",
            message="File uploaded successfully"
        )
        
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        
        # Clean up file if upload failed
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # Log error
        system_log = SystemLog(
            level="ERROR",
            message=f"File upload failed: {file.filename} - {str(e)}",
            component="file_upload"
        )
        db.add(system_log)
        db.commit()
        
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze-file", response_model=FileAnalysisResponse)
async def analyze_uploaded_file(
    request: FileAnalysisRequest,
    db: Session = Depends(get_db)
):
    """Analyze previously uploaded file"""
    
    # Get file upload record
    file_upload = db.query(FileUploadModel).filter(FileUploadModel.id == request.file_id).first()
    if not file_upload:
        raise HTTPException(status_code=404, detail="File not found")
    
    if not os.path.exists(file_upload.file_path):
        raise HTTPException(status_code=404, detail="Physical file not found")
    
    try:
        # Create query history record
        query = QueryHistory(
            query_type=f"file_analysis_{request.analysis_type}",
            input_text=f"Analyze file: {file_upload.filename}",
            input_file_path=file_upload.file_path,
            ai_provider=request.ai_provider,
            status="processing"
        )
        db.add(query)
        db.commit()
        db.refresh(query)
        
        logger.info(f"Starting file analysis {query.id} for file {file_upload.filename}")
        
        # Log system activity
        system_log = SystemLog(
            level="INFO",
            message=f"File analysis started: {file_upload.filename} (Type: {request.analysis_type})",
            component="file_analysis",
            query_id=query.id
        )
        db.add(system_log)
        db.commit()
        
        start_time = datetime.utcnow()
        
        # Mock analysis (replace with actual AI agent call)
        import asyncio
        await asyncio.sleep(2)  # Simulate processing time
        
        # Generate mock result based on analysis type
        if request.analysis_type == "analyze":
            result = f"Complete analysis of {file_upload.filename}: This file contains various elements and content relevant to the AI Challenge 2025 competition."
        elif request.analysis_type == "extract_text":
            result = f"Text extracted from {file_upload.filename}: Sample text content found in the file."
        elif request.analysis_type == "describe":
            result = f"Description of {file_upload.filename}: A {file_upload.file_type} file with detailed content and structures."
        else:
            result = f"General analysis of {file_upload.filename} completed."
        
        end_time = datetime.utcnow()
        processing_time = (end_time - start_time).total_seconds()
        
        # Update query with result
        query.response = result
        query.processing_time = processing_time
        query.status = "completed"
        query.updated_at = end_time
        db.commit()
        
        # Mark file as processed
        file_upload.processed = True
        db.commit()
        
        # Log completion
        system_log = SystemLog(
            level="INFO",
            message=f"File analysis {query.id} completed in {processing_time:.2f}s",
            component="file_analysis",
            query_id=query.id
        )
        db.add(system_log)
        db.commit()
        
        return FileAnalysisResponse(
            query_id=query.id,
            file_id=file_upload.id,
            analysis_type=request.analysis_type,
            result=result,
            status="success",
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Error analyzing file: {e}")
        
        # Update query status if query was created
        if 'query' in locals():
            query.status = "error"
            query.response = str(e)
            query.updated_at = datetime.utcnow()
            db.commit()
            
            # Log error
            system_log = SystemLog(
                level="ERROR",
                message=f"File analysis {query.id} failed: {str(e)}",
                component="file_analysis",
                query_id=query.id
            )
            db.add(system_log)
            db.commit()
        
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/uploads")
async def list_uploaded_files(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all uploaded files"""
    
    files = db.query(FileUploadModel).offset(skip).limit(limit).all()
    
    return {
        "files": [
            {
                "id": file.id,
                "filename": file.filename,
                "file_type": file.file_type,
                "file_size": file.file_size,
                "uploaded_at": file.uploaded_at,
                "processed": file.processed
            }
            for file in files
        ],
        "total": db.query(FileUploadModel).count()
    }

@router.delete("/uploads/{file_id}")
async def delete_uploaded_file(
    file_id: int,
    db: Session = Depends(get_db)
):
    """Delete uploaded file"""
    
    file_upload = db.query(FileUploadModel).filter(FileUploadModel.id == file_id).first()
    if not file_upload:
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        # Delete physical file
        if os.path.exists(file_upload.file_path):
            os.remove(file_upload.file_path)
        
        # Delete database record
        db.delete(file_upload)
        db.commit()
        
        # Log deletion
        system_log = SystemLog(
            level="INFO",
            message=f"File deleted: {file_upload.filename} (ID: {file_id})",
            component="file_upload"
        )
        db.add(system_log)
        db.commit()
        
        return {"message": "File deleted successfully"}
        
    except Exception as e:
        logger.error(f"Error deleting file: {e}")
        raise HTTPException(status_code=500, detail=str(e)) 