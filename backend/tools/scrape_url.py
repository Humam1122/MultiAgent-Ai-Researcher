"""
URL Scraping Tool using Requests + BeautifulSoup4.
Removes scripts, styles, nav, footer. Uses Mozilla User Agent.
Timeout: 8 seconds. Limits output length.
"""

import requests
from bs4 import BeautifulSoup
from typing import Dict, Any, List
from langchain_core.tools import tool
import logging
import re

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}

@tool
def scrape_url(url: str, max_length: int = 8000) -> Dict[str, Any]:
    """
    Scrape and extract clean text content from a URL.
    
    Args:
        url: The URL to scrape
        max_length: Maximum characters to return (default 8000)
    
    Returns:
        Dict containing:
        - url: original URL
        - title: page title
        - content: cleaned text content
        - word_count: approximate word count
        - error: error message if failed
    """
    try:
        logger.info(f"Scraping URL: {url}")
        
        # Validate URL
        if not url.startswith(("http://", "https://")):
            return {"url": url, "error": "Invalid URL scheme. Must start with http:// or https://"}
        
        response = requests.get(
            url, 
            headers=HEADERS, 
            timeout=8,
            allow_redirects=True
        )
        response.raise_for_status()
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(response.content, "lxml")
        
        # Remove unwanted elements
        for element in soup(["script", "style", "nav", "footer", "header", "aside", "form", "noscript"]):
            element.decompose()
        
        # Remove common ad/tracking classes/ids (heuristic)
        for tag in soup.find_all(True):
            if tag.get("class"):
                classes = " ".join(tag.get("class", []))
                if any(x in classes.lower() for x in ["ad", "ads", "banner", "cookie", "popup", "modal"]):
                    tag.decompose()
        
        # Extract title
        title = soup.title.string.strip() if soup.title else "No Title"
        
        # Get main content - prefer article or main, fallback to body
        main_content = soup.find("article") or soup.find("main") or soup.find("div", {"id": "content"}) or soup.body
        
        if main_content:
            # Get text, clean whitespace
            text = main_content.get_text(separator="\n", strip=True)
        else:
            text = soup.get_text(separator="\n", strip=True)
        
        # Clean up excessive newlines and whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' +', ' ', text)
        text = text.strip()
        
        # Limit length
        if len(text) > max_length:
            text = text[:max_length] + "... [content truncated]"
        
        word_count = len(text.split())
        
        result = {
            "url": url,
            "title": title,
            "content": text,
            "word_count": word_count,
            "status": "success"
        }
        
        logger.info(f"Successfully scraped {url}: {word_count} words")
        return result
        
    except requests.Timeout:
        logger.error(f"Timeout scraping {url}")
        return {"url": url, "error": "Request timed out after 8 seconds"}
    except requests.RequestException as e:
        logger.error(f"Request error for {url}: {str(e)}")
        return {"url": url, "error": f"Request failed: {str(e)}"}
    except Exception as e:
        logger.error(f"Unexpected error scraping {url}: {str(e)}")
        return {"url": url, "error": f"Scraping failed: {str(e)}"}


@tool
def batch_scrape_urls(urls: List[str], max_per_url: int = 6000) -> List[Dict[str, Any]]:
    """
    Scrape multiple URLs in sequence (for Reader Agent).
    Limits total output to avoid token overflow.
    """
    results = []
    total_chars = 0
    
    for url in urls[:5]:  # Limit to 5 URLs max to prevent overload
        result = scrape_url(url, max_length=max_per_url)
        results.append(result)
        if "content" in result:
            total_chars += len(result["content"])
        if total_chars > 25000:  # Hard cap on total scraped content
            break
    
    return results