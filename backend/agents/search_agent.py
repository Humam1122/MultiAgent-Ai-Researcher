"""
Search Agent: Uses create_agent() with web_search tool.
Specialized for finding relevant sources on the internet.
"""

from typing import List, Dict, Any
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from llm.factory import get_llm
from tools.web_search import web_search
import logging

logger = logging.getLogger(__name__)

SEARCH_SYSTEM_PROMPT = """You are an expert web researcher and information scout.

Your role:
1. Take a research topic and generate highly effective search queries.
2. Use the web_search tool to find the most relevant, high-quality, and recent sources.
3. Evaluate results for credibility, relevance, and diversity of perspectives.
4. Select the top 5-8 most useful URLs for further reading.
5. Return a structured summary of findings including:
   - Key insights from search results
   - List of top recommended URLs with brief justification
   - Any direct answers or key facts discovered

Always prioritize:
- Authoritative sources (academic, government, reputable news)
- Recent publications (2024-2026)
- Diverse viewpoints

Format your final response clearly with bullet points and numbered lists where appropriate.
Do not hallucinate sources. Only use information returned by the web_search tool."""

def create_search_agent(model_provider: str = None, model_name: str = None):
    """
    Create the Search Agent using modern LangChain create_agent().
    
    Returns a runnable agent that can be invoked with messages.
    """
    llm = get_llm(provider=model_provider, model_name=model_name, temperature=0.1)
    
    tools = [web_search]
    
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=SEARCH_SYSTEM_PROMPT,
        # response_format can be added for structured output if needed
    )
    
    logger.info("Search Agent created successfully")
    return agent


def run_search_agent(topic: str, model_provider: str = None) -> Dict[str, Any]:
    """
    Execute the search agent on a topic.
    Returns structured results for the pipeline.
    """
    agent = create_search_agent(model_provider=model_provider)
    
    messages = [
        HumanMessage(content=f"Research the following topic thoroughly: {topic}")
    ]
    
    try:
        result = agent.invoke({"messages": messages})
        
        # Extract the final message content
        final_message = result["messages"][-1]
        content = final_message.content if hasattr(final_message, 'content') else str(final_message)
        if isinstance(content, list):
            text_parts = []
            for part in content:
                if isinstance(part, dict) and "text" in part:
                    text_parts.append(part["text"])
                elif isinstance(part, str):
                    text_parts.append(part)
                else:
                    text_parts.append(str(part))
            content = "\n".join(text_parts)
        
        # Parse any tool results if present (for sources)
        sources = []
        for msg in result.get("messages", []):
            if msg.__class__.__name__ == 'ToolMessage' or getattr(msg, 'type', None) == 'tool':
                try:
                    import json
                    content_str = msg.content
                    if isinstance(content_str, str) and content_str.strip().startswith('['):
                        tool_data = json.loads(content_str)
                        if isinstance(tool_data, list):
                            for item in tool_data:
                                if isinstance(item, dict) and "url" in item:
                                    sources.append({
                                        "title": item.get("title", "Untitled"),
                                        "url": item.get("url", ""),
                                        "snippet": item.get("snippet", "")
                                    })
                except Exception as parse_err:
                    logger.warning(f"Failed to parse ToolMessage content: {str(parse_err)}")
        
        logger.info(f"Search Agent completed for topic: {topic}")
        
        raw_messages = []
        for m in result.get("messages", []):
            if hasattr(m, 'content'):
                c = m.content
                if isinstance(c, list):
                    c = " ".join(str(p) for p in c)
                raw_messages.append(c)
                
        return {
            "topic": topic,
            "search_summary": content,
            "raw_messages": raw_messages,
            "sources": sources,
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"Search Agent failed: {str(e)}")
        return {
            "topic": topic,
            "search_summary": f"Search failed: {str(e)}",
            "status": "error",
            "error": str(e)
        }