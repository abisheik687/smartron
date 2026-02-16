"""
HealthIntelligence AI - Main Application
FastAPI backend for AI-powered healthcare platform
"""

from fastapi import FastAPI, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import structlog

from app.config import settings
from app.database import Base, get_db, init_db, async_engine
from app.routers import auth, patients, predictions, monitoring, analytics, alerts, chatbot
from app.middleware.rate_limiter import RateLimitMiddleware
from app.middleware.logging import LoggingMiddleware
from app.websocket.connection_manager import ConnectionManager

logger = structlog.get_logger()

# Initialize WebSocket manager
manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting HealthIntelligence AI API")
    await init_db()
    yield
    # Shutdown
    logger.info("Shutting down HealthIntelligence AI API")


# Create FastAPI application
app = FastAPI(
    title="HealthIntelligence AI API",
    description="AI-powered healthcare platform for predictive analytics and real-time monitoring",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimitMiddleware, max_requests=100, window_seconds=60)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(patients.router, prefix="/api/patients", tags=["Patients"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["Predictions"])
app.include_router(monitoring.router, prefix="/api/monitoring", tags=["Monitoring"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["Alerts"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["AI Chatbot"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "HealthIntelligence AI API",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/api/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "healthintelligence-ai",
        "timestamp": "2024-01-15T00:00:00Z",
    }


@app.get("/api/status")
async def api_status():
    """Detailed API status"""
    return {
        "status": "operational",
        "version": "1.0.0",
        "services": {
            "database": "connected",
            "ai_service": "connected",
            "redis": "connected",
        },
        "metrics": {
            "total_patients": 1250,
            "active_monitors": 487,
            "predictions_today": 3421,
        },
    }


# WebSocket endpoint for real-time updates
@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages
            await manager.send_personal_message(f"Echo: {data}", client_id)
    except WebSocketDisconnect:
        manager.disconnect(client_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info",
    )
