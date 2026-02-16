"""
FastAPI Main Application
Akdeniz Üniversitesi Network İzleme Sistemi
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.core.database import engine, Base
from app.api import buildings, devices, alerts, metrics
from app.services.monitoring_service import MonitoringService
from app.services.websocket_manager import WebSocketManager

# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# WebSocket Manager
ws_manager = WebSocketManager()

# Monitoring Service
monitoring_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting Akdeniz University Network Monitoring System...")
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")
    
    # Start monitoring service
    global monitoring_service
    monitoring_service = MonitoringService(ws_manager)
    await monitoring_service.start()
    logger.info("Monitoring service started")
    
    yield
    
    # Shutdown
    logger.info("Shutting down monitoring service...")
    if monitoring_service:
        await monitoring_service.stop()
    logger.info("Application shutdown complete")


# FastAPI application
app = FastAPI(
    title="Akdeniz University Network Monitoring API",
    description="Real-time network device monitoring and visualization system",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(buildings.router, prefix="/api/buildings", tags=["Buildings"])
app.include_router(devices.router, prefix="/api/devices", tags=["Devices"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["Alerts"])
app.include_router(metrics.router, prefix="/api/metrics", tags=["Metrics"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Akdeniz University Network Monitoring API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "monitoring_active": monitoring_service.is_running if monitoring_service else False
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            logger.info(f"Received WebSocket message: {data}")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=True
    )
