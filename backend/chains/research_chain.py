"""
Research Chain: LCEL-based chain for organizing findings into a structured report.
Uses modern LangChain patterns (no LLMChain).
"""

from typing import Dict, Any, List
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from llm.factory import get_llm
import logging

logger = logging.getLogger(__name__)

RESEARCH_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a world-class research analyst and report writer.

Your task is to synthesize all provided information into a comprehensive, well-structured research report.

Structure the report as follows:

# Research Report: [Topic]

## Executive Summary
(2-3 paragraphs overview)

## Key Findings
- Bullet points of major discoveries

## Detailed Analysis
### Section 1: [Theme]
...
### Section 2: [Theme]
...

## Sources and Evidence
- Numbered list with citations

## Limitations and Gaps
- Honest assessment of what is missing or uncertain

## Recommendations / Future Directions
- Actionable insights

Guidelines:
- Be objective and evidence-based.
- Use markdown for formatting (headings, bullets, bold).
- Cite sources inline where possible (e.g., [Source 1]).
- Aim for 800-1500 words.
- Highlight contradictions in sources.
- Use professional, academic tone without jargon overload.

Input will include:
- Original topic
- Search results summary
- Scraped content summaries
- Any previous feedback"""),
    ("human", """Topic: {topic}

Search Results Summary:
{search_results}

Scraped Content:
{scraped_content}

Generate the structured research report now.""")
])

def create_research_chain(model_provider: str = None, model_name: str = None):
    """
    Create an LCEL research chain.
    Returns a runnable that takes a dict and outputs the report string.
    """
    llm = get_llm(provider=model_provider, model_name=model_name, temperature=0.2)
    
    chain = (
        RESEARCH_PROMPT 
        | llm 
        | StrOutputParser()
    )
    
    logger.info("Research Chain (LCEL) created successfully")
    return chain


def run_research_chain(
    topic: str, 
    search_results: str, 
    scraped_content: str,
    model_provider: str = None
) -> str:
    """Execute the research chain."""
    chain = create_research_chain(model_provider=model_provider)
    
    input_data = {
        "topic": topic,
        "search_results": search_results[:4000] if len(search_results) > 4000 else search_results,  # Truncate for context
        "scraped_content": scraped_content[:6000] if len(scraped_content) > 6000 else scraped_content
    }
    
    try:
        report = chain.invoke(input_data)
        logger.info("Research Chain completed successfully")
        return report
    except Exception as e:
        logger.error(f"Research Chain failed: {str(e)}")
        return f"Error generating report: {str(e)}"