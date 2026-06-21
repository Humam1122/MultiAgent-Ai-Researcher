"""
FastAPI Routes for the Multi-Agent Research System.
Production-ready with validation, error handling, and CORS.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
import json
import asyncio
from typing import Optional

from schemas.research import ResearchRequest, ResearchResponse, ProgressUpdate
from pipeline.research_pipeline import ResearchPipeline
from llm.factory import model_factory
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["research"])

@router.post("/research", response_model=ResearchResponse)
async def start_research(request: ResearchRequest, provider: Optional[str] = None):
    """
    Start a full research pipeline.
    
    POST /api/research
    Body: {"topic": "Your research topic"}
    
    Returns complete report, feedback, and sources.
    """
    try:
        logger.info(f"Received research request for topic: {request.topic}")
        
        # Use specified provider or default
        active_provider = provider or model_factory.active_provider
        
        pipeline = ResearchPipeline(provider=active_provider)
        result = pipeline.run(request.topic)
        
        return result
        
    except Exception as e:
        logger.error(f"Research endpoint error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Research failed: {str(e)}")


@router.post("/research/stream")
async def stream_research(request: ResearchRequest, provider: Optional[str] = None):
    """
    Stream research progress and final result.
    Uses Server-Sent Events (SSE) for real-time updates.
    """
    async def event_generator():
        try:
            active_provider = provider or model_factory.active_provider
            pipeline = ResearchPipeline(provider=active_provider)
            
            # Run in background thread to not block
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(pipeline.run, request.topic)
                
                # Stream progress while running
                last_progress_len = 0
                while not future.done():
                    current_progress = pipeline.get_progress()
                    if len(current_progress) > last_progress_len:
                        for update in current_progress[last_progress_len:]:
                            yield f"data: {json.dumps({'type': 'progress', 'data': update})}\n\n"
                        last_progress_len = len(current_progress)
                    await asyncio.sleep(0.5)
                
                # Get final result
                result = future.result()
                
                # Send final result
                yield f"data: {json.dumps({'type': 'result', 'data': result.model_dump(mode='json')})}\n\n"
                yield "data: [DONE]\n\n"
                
        except Exception as e:
            error_data = {"type": "error", "message": str(e)}
            yield f"data: {json.dumps(error_data)}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.get("/providers")
async def list_providers():
    """List available LLM providers and models."""
    return {
        "active_provider": model_factory.active_provider,
        "active_model": model_factory.active_model,
        "available_providers": model_factory.list_available_models()
    }


@router.post("/switch-provider")
async def switch_provider(provider: str, model: Optional[str] = None):
    """Dynamically switch LLM provider (for testing/admin)."""
    try:
        new_model = model_factory.switch_provider(provider, model)
        return {
            "status": "success",
            "new_provider": provider,
            "new_model": model or model_factory.active_model,
            "message": "Provider switched successfully. Changes take effect on next request."
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "provider": model_factory.active_provider,
        "model": model_factory.active_model,
        "timestamp": "2026-06-07"
    }