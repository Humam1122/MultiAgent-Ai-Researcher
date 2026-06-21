"""
Research Pipeline: Orchestrates the multi-agent research workflow.
Search Agent → Reader Agent → Research Chain → Critic Chain → Final State
Uses shared state and modern patterns.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from schemas.research import AgentState, Source, ResearchResponse
from agents.search_agent import run_search_agent
from agents.reader_agent import run_reader_agent
from chains.research_chain import run_research_chain
from chains.critic_chain import run_critic_chain
from llm.factory import model_factory

logger = logging.getLogger(__name__)


class ResearchPipeline:
    """
    Production-grade pipeline for autonomous multi-agent research.
    Supports streaming progress and full error handling.
    """
    
    def __init__(self, provider: Optional[str] = None):
        self.provider = provider or model_factory.active_provider
        self.state = AgentState()
        self.progress_log: List[Dict[str, Any]] = []
    
    def _update_progress(self, step: str, status: str, message: str, data: Optional[Dict] = None):
        """Log progress for streaming/UI updates."""
        update = {
            "step": step,
            "status": status,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
            "data": data or {}
        }
        self.progress_log.append(update)
        logger.info(f"[{step}] {status}: {message}")
        return update
    
    def run(self, topic: str) -> ResearchResponse:
        """
        Execute the full research pipeline.
        
        Returns a complete ResearchResponse with report, feedback, sources.
        """
        self.state = AgentState(topic=topic)
        self.progress_log = []
        
        try:
            # Step 1: Search Agent
            self._update_progress("search", "started", f"Starting web search for: {topic}")
            search_result = run_search_agent(topic, model_provider=self.provider)
            self.state.search_results = search_result.get("search_summary", "")
            self._update_progress("search", "completed", "Web search completed", {"results_count": len(search_result.get("raw_messages", []))})
            
            if search_result.get("status") == "error":
                raise Exception(search_result.get("error", "Search failed"))
            
            # Extract sources from search (simplified parsing)
            self._extract_sources_from_search(search_result)
            
            # Step 2: Reader Agent
            self._update_progress("reader", "started", "Extracting content from top sources")
            reader_result = run_reader_agent(search_result, model_provider=self.provider)
            self.state.scraped_content = reader_result.get("scraped_summary", "")
            self._update_progress("reader", "completed", "Content extraction completed")
            
            if reader_result.get("status") == "error":
                logger.warning("Reader agent encountered issues, proceeding with available data")
            
            # Step 3: Research Chain (LCEL)
            self._update_progress("research", "started", "Synthesizing structured report")
            report = run_research_chain(
                topic=topic,
                search_results=self.state.search_results,
                scraped_content=self.state.scraped_content,
                model_provider=self.provider
            )
            self.state.report = report
            self._update_progress("research", "completed", "Report generated")
            
            # Step 4: Critic Chain (LCEL)
            self._update_progress("critic", "started", "Evaluating report quality")
            feedback = run_critic_chain(
                topic=topic,
                report=report,
                model_provider=self.provider
            )
            self.state.feedback = feedback
            self._update_progress("critic", "completed", "Critique completed")
            
            # Final assembly
            response = ResearchResponse(
                report=self.state.report,
                feedback=self.state.feedback,
                sources=self.state.sources,
                metadata={
                    "provider": self.provider,
                    "model": model_factory.current_config.get("model", "unknown"),
                    "steps_completed": len(self.progress_log),
                    "timestamp": datetime.utcnow().isoformat(),
                    "total_sources": len(self.state.sources)
                },
                status="completed"
            )
            
            self._update_progress("pipeline", "completed", "Research pipeline finished successfully")
            return response
            
        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}")
            self._update_progress("pipeline", "error", f"Pipeline error: {str(e)}")
            
            # Return partial results if available
            return ResearchResponse(
                report=self.state.report or "Report generation failed due to an error.",
                feedback=self.state.feedback or f"Error during research: {str(e)}",
                sources=self.state.sources,
                metadata={"error": str(e), "provider": self.provider},
                status="error"
            )
    
    def _extract_sources_from_search(self, search_result: Dict[str, Any]):
        """Parse sources from search agent output."""
        # 1. Try to load sources directly from parsed ToolMessage if available
        tool_sources = search_result.get("sources", [])
        if tool_sources:
            for src in tool_sources:
                # Basic deduplication
                if not any(s.url == src.get("url") for s in self.state.sources):
                    self.state.sources.append(Source(
                        title=src.get("title", "Untitled"),
                        url=src.get("url", ""),
                        snippet=src.get("snippet", "")
                    ))
            return

        # 2. Fallback to regex parsing if not available
        summary = search_result.get("search_summary", "")
        if isinstance(summary, list):
            summary = " ".join(str(p) for p in summary)
        elif not isinstance(summary, str):
            summary = str(summary)
            
        import re
        urls = re.findall(r'https?://[^\s\)]+', summary)
        
        for i, url in enumerate(urls[:8]):
            if not any(s.url == url for s in self.state.sources):
                self.state.sources.append(Source(
                    title=f"Source {i+1}",
                    url=url,
                    snippet=summary[max(0, summary.find(url)-50):summary.find(url)+100] if url in summary else ""
                ))
    
    def get_progress(self) -> List[Dict[str, Any]]:
        """Return progress log for streaming."""
        return self.progress_log
    
    @staticmethod
    def run_research(topic: str, provider: Optional[str] = None) -> ResearchResponse:
        """Static convenience method."""
        pipeline = ResearchPipeline(provider=provider)
        return pipeline.run(topic)