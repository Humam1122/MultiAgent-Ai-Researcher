"""
Main FastAPI Application Entry Point
Production-grade Multi-Agent AI Research System
"""

import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from api.routes import router as api_router
from llm.factory import model_factory


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        # Add file handler in production: logging.FileHandler("research_system.log")
    ]
)
logger = logging.getLogger(__name__)

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting Multi-Agent Research System...")
    logger.info(f"Active Provider: {model_factory.active_provider}")
    logger.info(f"Active Model: {model_factory.active_model}")
    
    # Verify API keys
    required_keys = ["TAVILY_API_KEY"]
    missing_keys = [k for k in required_keys if not os.getenv(k)]
    if missing_keys:
        logger.warning(f"Missing environment variables: {missing_keys}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Multi-Agent Research System...")


app = FastAPI(
    title="Multi-Agent AI Research System",
    description="Autonomous multi-agent research platform using LangChain 1.x, LangGraph, and modern LCEL patterns. Supports multiple LLM providers.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Middleware - configure for production
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Multi-Agent AI Research System API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
        "providers": "/api/providers"
    }


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    logger.info(f"Starting server on {host}:{port}")
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )