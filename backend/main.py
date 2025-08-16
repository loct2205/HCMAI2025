from fastapi import FastAPI, File, UploadFile, Form, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import uvicorn
import os
import asyncio
import json
import logging
from datetime import datetime
from typing import List, Optional
import aiofiles

from config import get_settings
from database import engine, get_db
from models import Base
from routes import text2image, image2text, video_analysis, file_upload, query_history, system_logs
from ai_agents import AIAgentManager
from websocket_manager import WebSocketManager

# Tạo tables
Base.metadata.create_all(bind=engine)

# Khởi tạo FastAPI app
app = FastAPI(
    title="AI Challenge 2025 - Multimedia Query Assistant",
    description="Hệ thống Trợ lý ảo thông minh hỗ trợ phân tích và truy xuất thông tin multimedia",
    version="1.0.0"
)

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Khởi tạo AI Agent Manager
ai_manager = AIAgentManager()

# Khởi tạo WebSocket Manager
websocket_manager = WebSocketManager()

# Mount static files
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(text2image.router, prefix="/api", tags=["Text to Image"])
app.include_router(image2text.router, prefix="/api", tags=["Image to Text"])
app.include_router(video_analysis.router, prefix="/api", tags=["Video Analysis"])
app.include_router(file_upload.router, prefix="/api", tags=["File Upload"])
app.include_router(query_history.router, prefix="/api", tags=["Query History"])
app.include_router(system_logs.router, prefix="/api", tags=["System Logs"])

@app.get("/")
async def root():
    return {
        "message": "AI Challenge 2025 - Multimedia Query Assistant",
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "/api/text2image",
            "/api/image2text", 
            "/api/video/keyframe",
            "/api/video/query",
            "/api/upload",
            "/api/history",
            "/api/logs"
        ]
    }

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "ai_agents": {
            "gemini": ai_manager.is_gemini_available(),
            "openai": ai_manager.is_openai_available(),
            "claude": ai_manager.is_claude_available()
        }
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Broadcast message to all connected clients
            await websocket_manager.broadcast(json.dumps({
                "type": "system_update",
                "timestamp": datetime.now().isoformat(),
                "data": message
            }))
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        websocket_manager.disconnect(websocket)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting AI Challenge 2025 Multimedia Query Assistant")
    await ai_manager.initialize()

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down AI Challenge 2025 Multimedia Query Assistant")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    ) 