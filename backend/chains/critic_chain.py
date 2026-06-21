"""
Critic Chain: LCEL-based chain for evaluating and scoring the research report.
"""

from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from llm.factory import get_llm
import logging

logger = logging.getLogger(__name__)

CRITIC_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a rigorous academic peer reviewer and quality assurance expert.

Your task is to critically evaluate the provided research report on multiple dimensions.

Evaluation Criteria (score each 1-10 and provide justification):

1. **Comprehensiveness** (1-10): Does it cover the topic thoroughly?
2. **Accuracy & Evidence** (1-10): Are claims well-supported by sources?
3. **Objectivity & Balance** (1-10): Are multiple perspectives represented?
4. **Clarity & Structure** (1-10): Is the report well-organized and readable?
5. **Depth of Analysis** (1-10): Does it go beyond surface-level summary?
6. **Source Quality & Citation** (1-10): Are sources credible and properly referenced?
7. **Original Insights** (1-10): Does it add value beyond regurgitating sources?

Overall Score: Average of the above (out of 10)

Then provide:
- Specific strengths
- Specific weaknesses with examples
- Concrete suggestions for improvement (prioritized)
- Missing information or angles
- Potential biases identified

Format your response professionally with clear sections and bullet points.
Be constructive but honest. Aim to help improve the report significantly."""),
    ("human", """Original Topic: {topic}

Research Report to Critique:
{report}

Provide your detailed critique and improvement suggestions now.""")
])

def create_critic_chain(model_provider: str = None, model_name: str = None):
    """Create the LCEL Critic chain."""
    llm = get_llm(provider=model_provider, model_name=model_name, temperature=0.1)
    
    chain = (
        CRITIC_PROMPT 
        | llm 
        | StrOutputParser()
    )
    
    logger.info("Critic Chain (LCEL) created successfully")
    return chain


def run_critic_chain(
    topic: str, 
    report: str,
    model_provider: str = None
) -> str:
    """Execute the critic chain."""
    chain = create_critic_chain(model_provider=model_provider)
    
    input_data = {
        "topic": topic,
        "report": report[:8000] if len(report) > 8000 else report  # Truncate
    }
    
    try:
        feedback = chain.invoke(input_data)
        logger.info("Critic Chain completed successfully")
        return feedback
    except Exception as e:
        logger.error(f"Critic Chain failed: {str(e)}")
        return f"Error generating critique: {str(e)}"