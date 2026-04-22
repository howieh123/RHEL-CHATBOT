from bs4 import BeautifulSoup
from crawl4ai import AsyncWebCrawler
import logging

logger = logging.getLogger(__name__)

def clean_html(html: str) -> str:
    """
    Parses RHEL documentation HTML, removes scripts/styles, and returns clean text.

    Args:
        html: The raw HTML content to be cleaned.

    Returns:
        The cleaned text content. Returns an empty string if input is empty or invalid.
    """
    if not html:
        return ""
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.extract()
        
        text = soup.get_text(separator='\n')
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return '\n'.join(lines)
    except Exception as e:
        logger.error(f"Error cleaning HTML: {e}")
        return ""

async def fetch_rhel_page(url: str) -> str:
    """
    Fetches a RHEL page from the given URL using the AsyncWebCrawler.

    Args:
        url: The URL of the RHEL page to fetch.

    Returns:
        The fetched Markdown content. Returns an empty string on failure.

    Raises:
        Network or processing exceptions during the crawl.
    """
    try:
        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=url)
            if result.success:
                return result.markdown
            else:
                logger.error(f"Failed to fetch {url}: {result.error_message}")
                return ""
    except Exception as e:
        logger.error(f"Exception while fetching {url}: {e}")
        return ""
