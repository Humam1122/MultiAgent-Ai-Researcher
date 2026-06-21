"""
Web Search Tool using Tavily (LangChain integration).
Returns structured results: title, url, snippet.
"""

import os
from typing import List, Dict, Any
from langchain_core.tools import tool
from langchain_community.tools import TavilySearchResults
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)
load_dotenv()

# Initialize Tavily search tool
# max_results controls how many results per search
tavily_search = TavilySearchResults(
    max_results=8,
    include_answer=True,
    include_raw_content=False,
    include_images=False,
    search_depth="advanced",  # or "basic"
)

@tool
def web_search(query: str) -> List[Dict[str, Any]]:
    """
    Search the web for information on a given topic using Tavily.
    
    Args:
        query: The search query string (e.g., "latest AI research 2026")
    
    Returns:
        List of search results, each containing:
        - title: str
        - url: str
        - snippet: str (content summary)
        - score: float (relevance if available)
    """
    try:
        tavily_key = os.getenv("TAVILY_API_KEY")
        if not tavily_key or tavily_key == "your_tavily_api_key_here":
            logger.warning("TAVILY_API_KEY not configured or placeholder. Using mock search results.")
            return [
                {
                    "title": f"Latest developments in {query}",
                    "url": "https://example.com/mock-search-1",
                    "snippet": f"This is a simulated search result for the query '{query}'. In a real environment, Tavily would return active web snippets. The Multi-Agent system will proceed to read from these URLs.",
                    "score": 0.95
                },
                {
                    "title": f"Research guide on {query}",
                    "url": "https://example.com/mock-search-2",
                    "snippet": f"A comprehensive guide discussing recent breakthroughs and trends in '{query}'. The Reader Agent will extract key facts and direct quotes from these resources.",
                    "score": 0.88
                }
            ]
        
        logger.info(f"Performing web search for: {query}")
        
        # Invoke Tavily
        results = tavily_search.invoke({"query": query})
        
        # Normalize output to consistent schema
        normalized_results = []
        for result in results:
            if isinstance(result, dict):
                normalized = {
                    "title": result.get("title", "Untitled"),
                    "url": result.get("url", ""),
                    "snippet": result.get("content", result.get("snippet", ""))[:500],  # Limit snippet length
                    "score": result.get("score", 0.0)
                }
                normalized_results.append(normalized)
            elif hasattr(result, 'title'):  # Handle if it's an object
                normalized_results.append({
                    "title": getattr(result, 'title', 'Untitled'),
                    "url": getattr(result, 'url', ''),
                    "snippet": getattr(result, 'content', '')[:500],
                    "score": getattr(result, 'score', 0.0)
                })
        
        logger.info(f"Web search returned {len(normalized_results)} results")
        return normalized_results
        
    except Exception as e:
        logger.error(f"Web search failed: {str(e)}")
        return [{"error": f"Search failed: {str(e)}"}]


@tool
def web_search_with_sources(query: str) -> Dict[str, Any]:
    """
    Enhanced search that also returns a direct answer if available.
    Useful for the Search Agent.
    """
    try:
        results = web_search(query)
        # Tavily sometimes provides a direct answer
        answer = None
        if results and isinstance(results[0], dict) and "answer" in results[0]:
            answer = results[0].get("answer")
        
        return {
            "query": query,
            "results": results,
            "direct_answer": answer
        }
    except Exception as e:
        return {"error": str(e), "results": []}