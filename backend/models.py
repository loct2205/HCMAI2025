from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class QueryHistory(Base):
    __tablename__ = "query_history"
    
    id = Column(Integer, primary_key=True, index=True)
    query_type = Column(String, nullable=False)  # textual_kis, video_kis, qa
    input_text = Column(Text)
    input_file_path = Column(String)
    ai_provider = Column(String, nullable=False)  # gemini, openai, claude
    response = Column(Text)
    processing_time = Column(Float)
    status = Column(String, default="pending")  # pending, processing, completed, error
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship to results
    results = relationship("QueryResult", back_populates="query")

class QueryResult(Base):
    __tablename__ = "query_results"
    
    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("query_history.id"))
    video_name = Column(String)
    frame_idx = Column(Integer)
    answer = Column(String)  # For Q&A queries
    confidence_score = Column(Float)
    ranking = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship back to query
    query = relationship("QueryHistory", back_populates="results")

class SystemLog(Base):
    __tablename__ = "system_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    level = Column(String, nullable=False)  # INFO, WARNING, ERROR, DEBUG
    message = Column(Text, nullable=False)
    component = Column(String)  # ai_agent, video_processor, etc.
    query_id = Column(Integer, ForeignKey("query_history.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class FileUpload(Base):
    __tablename__ = "file_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)
    
class APIConfiguration(Base):
    __tablename__ = "api_configurations"
    
    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String, nullable=False, unique=True)  # gemini, openai, claude
    api_key = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow) 