from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
import logging
from datetime import datetime, timedelta

from database import get_db
from models import SystemLog

logger = logging.getLogger(__name__)
router = APIRouter()

class SystemLogResponse(BaseModel):
    id: int
    level: str
    message: str
    component: Optional[str]
    query_id: Optional[int]
    created_at: datetime

class LogStatistics(BaseModel):
    total_logs: int
    logs_24h: int
    error_count: int
    warning_count: int
    info_count: int
    component_distribution: dict
    recent_errors: List[SystemLogResponse]

@router.get("/logs", response_model=List[SystemLogResponse])
async def get_system_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    level: Optional[str] = Query(None, regex="^(DEBUG|INFO|WARNING|ERROR)$"),
    component: Optional[str] = Query(None),
    query_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get paginated system logs with optional filters"""
    
    query_filter = db.query(SystemLog)
    
    # Apply filters
    if level:
        query_filter = query_filter.filter(SystemLog.level == level)
    if component:
        query_filter = query_filter.filter(SystemLog.component == component)
    if query_id:
        query_filter = query_filter.filter(SystemLog.query_id == query_id)
    if start_date:
        start_dt = datetime.fromisoformat(start_date)
        query_filter = query_filter.filter(SystemLog.created_at >= start_dt)
    if end_date:
        end_dt = datetime.fromisoformat(end_date)
        query_filter = query_filter.filter(SystemLog.created_at <= end_dt)
    
    # Order by most recent first
    logs = query_filter.order_by(SystemLog.created_at.desc()).offset(skip).limit(limit).all()
    
    return [
        SystemLogResponse(
            id=log.id,
            level=log.level,
            message=log.message,
            component=log.component,
            query_id=log.query_id,
            created_at=log.created_at
        )
        for log in logs
    ]

@router.get("/logs/stats", response_model=LogStatistics)
async def get_log_statistics(
    db: Session = Depends(get_db)
):
    """Get comprehensive log statistics"""
    
    # Total logs
    total_logs = db.query(SystemLog).count()
    
    # Logs in last 24 hours
    yesterday = datetime.utcnow() - timedelta(days=1)
    logs_24h = db.query(SystemLog).filter(SystemLog.created_at >= yesterday).count()
    
    # Count by level
    error_count = db.query(SystemLog).filter(SystemLog.level == "ERROR").count()
    warning_count = db.query(SystemLog).filter(SystemLog.level == "WARNING").count()
    info_count = db.query(SystemLog).filter(SystemLog.level == "INFO").count()
    
    # Component distribution
    component_counts = db.query(
        SystemLog.component,
        db.func.count(SystemLog.id).label('count')
    ).group_by(SystemLog.component).all()
    
    component_distribution = {
        comp if comp else "system": count 
        for comp, count in component_counts
    }
    
    # Recent errors (last 10)
    recent_errors = db.query(SystemLog).filter(
        SystemLog.level == "ERROR"
    ).order_by(SystemLog.created_at.desc()).limit(10).all()
    
    return LogStatistics(
        total_logs=total_logs,
        logs_24h=logs_24h,
        error_count=error_count,
        warning_count=warning_count,
        info_count=info_count,
        component_distribution=component_distribution,
        recent_errors=[
            SystemLogResponse(
                id=log.id,
                level=log.level,
                message=log.message,
                component=log.component,
                query_id=log.query_id,
                created_at=log.created_at
            )
            for log in recent_errors
        ]
    )

@router.get("/logs/live")
async def get_live_logs(
    level: Optional[str] = Query(None, regex="^(DEBUG|INFO|WARNING|ERROR)$"),
    component: Optional[str] = Query(None),
    last_minutes: int = Query(5, ge=1, le=60),
    db: Session = Depends(get_db)
):
    """Get live/recent logs for real-time monitoring"""
    
    # Get logs from last N minutes
    time_threshold = datetime.utcnow() - timedelta(minutes=last_minutes)
    query_filter = db.query(SystemLog).filter(SystemLog.created_at >= time_threshold)
    
    # Apply filters
    if level:
        query_filter = query_filter.filter(SystemLog.level == level)
    if component:
        query_filter = query_filter.filter(SystemLog.component == component)
    
    logs = query_filter.order_by(SystemLog.created_at.desc()).limit(100).all()
    
    return {
        "time_range_minutes": last_minutes,
        "total_logs": len(logs),
        "logs": [
            {
                "id": log.id,
                "level": log.level,
                "message": log.message,
                "component": log.component,
                "query_id": log.query_id,
                "created_at": log.created_at.isoformat(),
                "time_ago_seconds": (datetime.utcnow() - log.created_at).total_seconds()
            }
            for log in logs
        ]
    }

@router.get("/logs/components")
async def get_log_components(
    db: Session = Depends(get_db)
):
    """Get list of all available log components"""
    
    components = db.query(SystemLog.component).distinct().all()
    
    return {
        "components": [comp[0] if comp[0] else "system" for comp in components],
        "total_components": len(components)
    }

@router.delete("/logs/cleanup")
async def cleanup_old_logs(
    days_to_keep: int = Query(30, ge=1, le=365),
    dry_run: bool = Query(True),
    db: Session = Depends(get_db)
):
    """Clean up old logs (older than specified days)"""
    
    cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
    
    # Count logs to be deleted
    logs_to_delete = db.query(SystemLog).filter(SystemLog.created_at < cutoff_date).count()
    
    if dry_run:
        return {
            "dry_run": True,
            "logs_to_delete": logs_to_delete,
            "cutoff_date": cutoff_date.isoformat(),
            "message": f"Would delete {logs_to_delete} logs older than {days_to_keep} days"
        }
    
    try:
        # Actually delete the logs
        deleted_count = db.query(SystemLog).filter(SystemLog.created_at < cutoff_date).delete()
        db.commit()
        
        logger.info(f"Cleaned up {deleted_count} old logs")
        
        return {
            "dry_run": False,
            "deleted_count": deleted_count,
            "cutoff_date": cutoff_date.isoformat(),
            "message": f"Successfully deleted {deleted_count} logs older than {days_to_keep} days"
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error cleaning up logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/logs/search")
async def search_logs(
    search_term: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    case_sensitive: bool = Query(False),
    db: Session = Depends(get_db)
):
    """Search logs by message content"""
    
    try:
        if case_sensitive:
            query_filter = db.query(SystemLog).filter(SystemLog.message.contains(search_term))
        else:
            query_filter = db.query(SystemLog).filter(SystemLog.message.ilike(f"%{search_term}%"))
        
        # Get total count for pagination
        total_results = query_filter.count()
        
        # Get paginated results
        logs = query_filter.order_by(SystemLog.created_at.desc()).offset(skip).limit(limit).all()
        
        return {
            "search_term": search_term,
            "total_results": total_results,
            "returned_results": len(logs),
            "logs": [
                {
                    "id": log.id,
                    "level": log.level,
                    "message": log.message,
                    "component": log.component,
                    "query_id": log.query_id,
                    "created_at": log.created_at.isoformat()
                }
                for log in logs
            ]
        }
        
    except Exception as e:
        logger.error(f"Error searching logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/logs/export")
async def export_logs(
    level: Optional[str] = Query(None, regex="^(DEBUG|INFO|WARNING|ERROR)$"),
    component: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    format: str = Query("json", regex="^(json|txt)$"),
    db: Session = Depends(get_db)
):
    """Export logs in JSON or text format"""
    
    query_filter = db.query(SystemLog)
    
    # Apply filters
    if level:
        query_filter = query_filter.filter(SystemLog.level == level)
    if component:
        query_filter = query_filter.filter(SystemLog.component == component)
    if start_date:
        start_dt = datetime.fromisoformat(start_date)
        query_filter = query_filter.filter(SystemLog.created_at >= start_dt)
    if end_date:
        end_dt = datetime.fromisoformat(end_date)
        query_filter = query_filter.filter(SystemLog.created_at <= end_dt)
    
    logs = query_filter.order_by(SystemLog.created_at.desc()).all()
    
    if format == "txt":
        # Text format for easy reading
        text_logs = []
        for log in logs:
            timestamp = log.created_at.strftime("%Y-%m-%d %H:%M:%S")
            component_str = f"[{log.component}]" if log.component else "[system]"
            query_str = f"(Query {log.query_id})" if log.query_id else ""
            text_logs.append(f"{timestamp} {log.level} {component_str} {query_str} {log.message}")
        
        return {
            "format": "txt",
            "data": "\n".join(text_logs),
            "total_logs": len(logs)
        }
    
    # JSON format
    return {
        "format": "json",
        "data": [
            {
                "id": log.id,
                "level": log.level,
                "message": log.message,
                "component": log.component,
                "query_id": log.query_id,
                "created_at": log.created_at.isoformat()
            }
            for log in logs
        ],
        "total_logs": len(logs)
    } 