import asyncio
from typing import List, Set
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from crawl4ai import AsyncWebCrawler
import logging

logger = logging.getLogger(__name__)

def clean_html(html: str) -> str:
    """Parses RHEL documentation HTML and returns clean text."""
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

def extract_links(html: str, base_url: str) -> List[str]:
    """Extracts internal links using broad Linux/Unix matching."""
    soup = BeautifulSoup(html, 'html.parser')
    links = []
    parsed_base = urlparse(base_url)
    
    # 1. Dynamically allow the current domain
    allowed_domains = {"access.redhat.com", "docs.redhat.com", "man7.org", "linux.die.net", "kernel.org", parsed_base.netloc}
    
    # 2. Broad Linux/Unix keywords
    linux_keywords = ["linux", "unix", "kernel", "bash", "shell", "command", "admin", "guide", "man", "how-to"]
    
    print(f"DEBUG: Extracting links from {base_url} (Domain: {parsed_base.netloc})")
    
    for a in soup.find_all('a', href=True):
        url = urljoin(base_url, a['href'])
        parsed_url = urlparse(url)
        
        # Must be on an allowed domain
        if parsed_url.netloc not in allowed_domains:
            continue
            
        path_lower = parsed_url.path.lower()
        
        # Match if it's in the same subdirectory or contains Linux keywords
        is_internal = path_lower.startswith(parsed_base.path.rsplit('/', 1)[0])
        is_linux_related = any(k in path_lower for k in linux_keywords)
        
        if is_internal or is_linux_related:
            # Clean fragment and query
            url = url.split('#')[0].split('?')[0]
            if url not in links:
                links.append(url)
    
    print(f"DEBUG: Extracted {len(links)} candidate links.")
    return links

async def fetch_rhel_page(url: str) -> str:
    """Fetches a single RHEL page as Markdown, ensuring JS is rendered."""
    try:
        async with AsyncWebCrawler() as crawler:
            # Added more robust settings for JS-heavy pages
            result = await crawler.arun(
                url=url,
                wait_for="body",
                timeout=30000
            )
            return result.markdown if result.success else ""
    except Exception as e:
        logger.error(f"Exception while fetching {url}: {e}")
        return ""

async def crawl_rhel_book(hub_url: str, max_pages: int = 50) -> List[str]:
    """
    Crawls a documentation book starting from a hub URL.
    Returns a list of markdown contents from all pages.
    """
    async with AsyncWebCrawler() as crawler:
        print(f"Fetching hub page: {hub_url}")
        # Fetch hub with JS rendering
        result = await crawler.arun(url=hub_url, wait_for="body")
        if not result.success:
            print(f"Failed to fetch hub: {result.error_message}")
            return []
            
        # Use the FINAL URL after redirects as the base for link extraction
        final_url = result.url
        if final_url != hub_url:
            print(f"Redirected to: {final_url}")
            
        all_pages = [result.markdown]
        links = extract_links(result.html, final_url)
        
        # If we got no links from the final URL, try one more time with a very relaxed path
        if len(links) <= 1:
            print("Few links found with strict path. Relaxing path filter...")
            links = extract_links_relaxed(result.html, final_url)
        
        # Filter links to ensure we are actually getting content pages
        content_links = [l for l in links if any(x in l for x in ["/html/", ".html", "assembly_", "con_", "ref_", "proc_"])]
        
        if not content_links and links:
            content_links = links
            
        links_to_crawl = [l for l in content_links if l != final_url and l != hub_url][:max_pages]
        
        print(f"Found {len(links_to_crawl)} potential content pages. Crawling...")
        
        # 2. Crawl sub-pages in batches
        for i in range(0, len(links_to_crawl), 5):
            batch = links_to_crawl[i:i+5]
            print(f"Batch {i//5 + 1}: Crawling {len(batch)} pages...")
            tasks = [crawler.arun(url=url) for url in batch]
            batch_results = await asyncio.gather(*tasks)
            for j, res in enumerate(batch_results):
                if res.success:
                    content_len = len(res.markdown)
                    all_pages.append(res.markdown)
                    print(f" - Successfully crawled: {batch[j]} ({content_len} chars)")
                else:
                    print(f" - Failed to crawl: {batch[j]} ({res.error_message})")
            
            # Add a small delay between batches to respect rate limits
            if i + 5 < len(links_to_crawl):
                await asyncio.sleep(2)
                    
        return all_pages

def extract_links_relaxed(html: str, base_url: str) -> List[str]:
    """Fallback link extraction with very relaxed path matching."""
    soup = BeautifulSoup(html, 'html.parser')
    links = []
    allowed_domains = {"access.redhat.com", "docs.redhat.com"}
    
    # Just stay on the same documentation domains, don't worry about the path
    for a in soup.find_all('a', href=True):
        url = urljoin(base_url, a['href'])
        parsed_url = urlparse(url)
        if parsed_url.netloc in allowed_domains:
            url = url.split('#')[0].split('?')[0]
            if url not in links:
                links.append(url)
    return links
