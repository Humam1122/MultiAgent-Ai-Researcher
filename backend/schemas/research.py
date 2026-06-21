"""
Pydantic v2 schemas for the Multi-Agent Research System.
All inputs/outputs validated with strict typing.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class ResearchRequest(BaseModel):
    """Input schema for /research endpoint."""
    topic: str = Field(
        ..., 
        min_length=3, 
        max_length=500,
        description="Research topic or question to investigate",
        examples=["Artificial Intelligence in Healthcare", "Latest developments in quantum computing"]
    )
    
    @field_validator('topic')
    @classmethod
    def validate_topic(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Topic cannot be empty or whitespace")
        return v.strip()


class Source(BaseModel):
    """Individual source citation."""
    title: str = Field(..., description="Title of the source")
    url: str = Field(..., description="URL of the source")
    snippet: Optional[str] = Field(None, description="Brief excerpt or summary")
    relevance_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Relevance score if available")


class ResearchResponse(BaseModel):
    """Output schema for completed research."""
    report: str = Field(..., description="The final structured research report in Markdown")
    feedback: str = Field(..., description="Critic agent's evaluation and suggestions")
    sources: List[Source] = Field(default_factory=list, description="List of cited sources with metadata")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata: model used, timestamps, agent stats"
    )
    status: str = Field(default="completed", description="Status of the research task")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentState(BaseModel):
    """Shared state object for the research pipeline."""
    topic: str = ""
    search_results: List[Dict[str, Any]] = Field(default_factory=list)
    scraped_content: List[Dict[str, Any]] = Field(default_factory=list)
    report: str = ""
    feedback: str = ""
    sources: List[Source] = Field(default_factory=list)
    error: Optional[str] = None
    progress: List[str] = Field(default_factory=list)  # For streaming progress updates
    
    class Config:
        arbitrary_types_allowed = True


class ProgressUpdate(BaseModel):
    """Schema for streaming progress updates."""
    step: str
    status: str  # "started", "in_progress", "completed", "error"
    message: str
    data: Optional[Dict[str, Any]] = None