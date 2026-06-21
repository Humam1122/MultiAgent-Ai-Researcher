"""
Reader Agent: Uses create_agent() with scrape_url tool.
Specialized for extracting and summarizing content from URLs.
"""

from typing import List, Dict, Any
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from llm.factory import get_llm
from tools.scrape_url import scrape_url, batch_scrape_urls
import logging

logger = logging.getLogger(__name__)

READER_SYSTEM_PROMPT = """You are an expert content analyst and information extractor.

Your role:
1. Receive a list of URLs and/or search results.
2. Use the scrape_url tool (or batch_scrape_urls) to fetch and clean content from the most promising URLs.
3. Extract key facts, statistics, arguments, and insights relevant to the research topic.
4. Summarize each source concisely while preserving important details and direct quotes.
5. Identify contradictions or gaps in the information.
6. Compile all extracted information into a structured knowledge base.

Guidelines:
- Focus on factual, verifiable information.
- Note the source URL for every piece of information.
- Limit each source summary to 400-600 words.
- Flag low-quality or biased content.
- Prioritize primary sources and peer-reviewed material where available.

Output format:
For each source:
**Source: [Title] ([URL])**
Key Points:
- ...
- ...
Direct Quotes:
- "..."
Relevance to Topic: ...

Then provide an overall synthesis of findings across all sources."""

def create_reader_agent(model_provider: str = None, model_name: str = None):
    """Create the Reader Agent using create_agent()."""
    llm = get_llm(provider=model_provider, model_name=model_name, temperature=0.0)
    
    tools = [scrape_url, batch_scrape_urls]
    
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=READER_SYSTEM_PROMPT,
    )
    
    logger.info("Reader Agent created successfully")
    return agent


def run_reader_agent(search_results: Dict[str, Any], urls: List[str] = None, model_provider: str = None) -> Dict[str, Any]:
    """
    Run the reader agent on search results or explicit URLs.
    """
    agent = create_reader_agent(model_provider=model_provider)
    
    # Extract URLs from search results if not provided
    if not urls and "search_summary" in search_results:
        # Simple extraction - in production, parse URLs more robustly
        import re
        urls = re.findall(r'https?://[^\s\)]+', search_results.get("search_summary", ""))
        urls = list(set(urls))[:6]  # Dedupe and limit
    
    if not urls:
        return {"error": "No URLs to scrape", "status": "error"}
    
    input_text = f"""Research Topic: {search_results.get('topic', 'Unknown')}
    
Search Summary:
{search_results.get('search_summary', '')}

Please scrape and analyze the following URLs:
{chr(10).join(f"- {u}" for u in urls[:5])}

Provide detailed extraction and synthesis."""
    
    messages = [HumanMessage(content=input_text)]
    
    try:
        result = agent.invoke({"messages": messages})
        final_content = result["messages"][-1].content if result.get("messages") else "No content generated"
        if isinstance(final_content, list):
            text_parts = []
            for part in final_content:
                if isinstance(part, dict) and "text" in part:
                    text_parts.append(part["text"])
                elif isinstance(part, str):
                    text_parts.append(part)
                else:
                    text_parts.append(str(part))
            final_content = "\n".join(text_parts)
        
        logger.info("Reader Agent completed successfully")
        
        return {
            "scraped_summary": final_content,
            "urls_processed": urls[:5],
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"Reader Agent failed: {str(e)}")
        return {
            "scraped_summary": f"Reading failed: {str(e)}",
            "status": "error",
            "error": str(e)
        }