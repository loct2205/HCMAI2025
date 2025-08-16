from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
import logging
from datetime import datetime

from database import get_db
from models import QueryHistory, QueryResult

logger = logging.getLogger(__name__)
router = APIRouter()

class QueryHistoryResponse(BaseModel):
    id: int
    query_type: str
    input_text: Optional[str]
    input_file_path: Optional[str]
    ai_provider: str
    response: Optional[str]
    processing_time: Optional[float]
    status: str
    created_at: datetime
    updated_at: datetime

class QueryResultResponse(BaseModel):
    id: int
    video_name: Optional[str]
    frame_idx: Optional[int]
    answer: Optional[str]
    confidence_score: Optional[float]
    ranking: Optional[int]
    created_at: datetime

class QueryHistoryDetailResponse(BaseModel):
    query: QueryHistoryResponse
    results: List[QueryResultResponse]

@router.get("/history", response_model=List[QueryHistoryResponse])
async def get_query_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    query_type: Optional[str] = Query(None),
    ai_provider: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get paginated query history with optional filters"""
    
    query_filter = db.query(QueryHistory)
    
    # Apply filters
    if query_type:
        query_filter = query_filter.filter(QueryHistory.query_type == query_type)
    if ai_provider:
        query_filter = query_filter.filter(QueryHistory.ai_provider == ai_provider)
    if status:
        query_filter = query_filter.filter(QueryHistory.status == status)
    
    # Order by most recent first
    queries = query_filter.order_by(QueryHistory.created_at.desc()).offset(skip).limit(limit).all()
    
    return [
        QueryHistoryResponse(
            id=query.id,
            query_type=query.query_type,
            input_text=query.input_text,
            input_file_path=query.input_file_path,
            ai_provider=query.ai_provider,
            response=query.response,
            processing_time=query.processing_time,
            status=query.status,
            created_at=query.created_at,
            updated_at=query.updated_at
        )
        for query in queries
    ]

@router.get("/history/{query_id}", response_model=QueryHistoryDetailResponse)
async def get_query_detail(
    query_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed information about a specific query including results"""
    
    query = db.query(QueryHistory).filter(QueryHistory.id == query_id).first()
    if not query:
        raise HTTPException(status_code=404, detail="Query not found")
    
    # Get query results
    results = db.query(QueryResult).filter(QueryResult.query_id == query_id).order_by(QueryResult.ranking).all()
    
    return QueryHistoryDetailResponse(
        query=QueryHistoryResponse(
            id=query.id,
            query_type=query.query_type,
            input_text=query.input_text,
            input_file_path=query.input_file_path,
            ai_provider=query.ai_provider,
            response=query.response,
            processing_time=query.processing_time,
            status=query.status,
            created_at=query.created_at,
            updated_at=query.updated_at
        ),
        results=[
            QueryResultResponse(
                id=result.id,
                video_name=result.video_name,
                frame_idx=result.frame_idx,
                answer=result.answer,
                confidence_score=result.confidence_score,
                ranking=result.ranking,
                created_at=result.created_at
            )
            for result in results
        ]
    )

@router.get("/history/stats")
async def get_query_statistics(
    db: Session = Depends(get_db)
):
    """Get query statistics and analytics"""
    
    # Total queries
    total_queries = db.query(QueryHistory).count()
    
    # Queries by status
    status_counts = db.query(
        QueryHistory.status,
        db.func.count(QueryHistory.id).label('count')
    ).group_by(QueryHistory.status).all()
    
    # Queries by type
    type_counts = db.query(
        QueryHistory.query_type,
        db.func.count(QueryHistory.id).label('count')
    ).group_by(QueryHistory.query_type).all()
    
    # Queries by AI provider
    provider_counts = db.query(
        QueryHistory.ai_provider,
        db.func.count(QueryHistory.id).label('count')
    ).group_by(QueryHistory.ai_provider).all()
    
    # Average processing times
    avg_processing_times = db.query(
        QueryHistory.query_type,
        db.func.avg(QueryHistory.processing_time).label('avg_time')
    ).filter(QueryHistory.processing_time.isnot(None)).group_by(QueryHistory.query_type).all()
    
    # Recent activity (last 24 hours)
    from datetime import timedelta
    yesterday = datetime.utcnow() - timedelta(days=1)
    recent_queries = db.query(QueryHistory).filter(QueryHistory.created_at >= yesterday).count()
    
    return {
        "total_queries": total_queries,
        "recent_queries_24h": recent_queries,
        "status_distribution": {status: count for status, count in status_counts},
        "type_distribution": {query_type: count for query_type, count in type_counts},
        "provider_distribution": {provider: count for provider, count in provider_counts},
        "average_processing_times": {query_type: float(avg_time) if avg_time else 0 for query_type, avg_time in avg_processing_times}
    }

@router.delete("/history/{query_id}")
async def delete_query(
    query_id: int,
    db: Session = Depends(get_db)
):
    """Delete a specific query and its results"""
    
    query = db.query(QueryHistory).filter(QueryHistory.id == query_id).first()
    if not query:
        raise HTTPException(status_code=404, detail="Query not found")
    
    try:
        # Delete associated results first
        db.query(QueryResult).filter(QueryResult.query_id == query_id).delete()
        
        # Delete the query
        db.delete(query)
        db.commit()
        
        logger.info(f"Query {query_id} deleted successfully")
        return {"message": "Query deleted successfully"}
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting query {query_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history/export")
async def export_query_history(
    query_type: Optional[str] = Query(None),
    ai_provider: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    format: str = Query("json", regex="^(json|csv)$"),
    db: Session = Depends(get_db)
):
    """Export query history data in JSON or CSV format"""
    
    query_filter = db.query(QueryHistory)
    
    # Apply filters
    if query_type:
        query_filter = query_filter.filter(QueryHistory.query_type == query_type)
    if ai_provider:
        query_filter = query_filter.filter(QueryHistory.ai_provider == ai_provider)
    if status:
        query_filter = query_filter.filter(QueryHistory.status == status)
    if start_date:
        start_dt = datetime.fromisoformat(start_date)
        query_filter = query_filter.filter(QueryHistory.created_at >= start_dt)
    if end_date:
        end_dt = datetime.fromisoformat(end_date)
        query_filter = query_filter.filter(QueryHistory.created_at <= end_dt)
    
    queries = query_filter.order_by(QueryHistory.created_at.desc()).all()
    
    data = [
        {
            "id": query.id,
            "query_type": query.query_type,
            "input_text": query.input_text,
            "ai_provider": query.ai_provider,
            "processing_time": query.processing_time,
            "status": query.status,
            "created_at": query.created_at.isoformat(),
            "updated_at": query.updated_at.isoformat()
        }
        for query in queries
    ]
    
    if format == "csv":
        # For CSV format, you might want to use pandas or csv module
        # For now, returning JSON with CSV indication
        return {
            "format": "csv",
            "data": data,
            "message": "CSV export not fully implemented yet - returning JSON"
        }
    
    return {
        "format": "json",
        "data": data,
        "total_records": len(data)
    } 