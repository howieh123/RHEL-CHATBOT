import asyncio
from typing import List, Set
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from crawl4ai import AsyncWebCrawler
from llama_index.core import Document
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
    """Extracts internal links using broad Linux/Unix matching and English-only filtering."""
    soup = BeautifulSoup(html, 'html.parser')
    links = []
    parsed_base = urlparse(base_url)
    
    # 1. Allowed domains
    allowed_domains = {"access.redhat.com", "docs.redhat.com", "man7.org", "linux.die.net", "kernel.org", parsed_base.netloc}
    
    # 2. Broad Linux/Unix keywords
    linux_keywords = ["linux", "unix", "kernel", "bash", "shell", "command", "admin", "guide", "man", "how-to"]
    
    # 3. Non-English patterns to SKIP
    non_en_patterns = ["/ja/", "/zh/", "/de/", "/ko/", "/fr/", "/it/", "/es/", "/pt/"]
    
    print(f"DEBUG: Extracting links from {base_url} (Domain: {parsed_base.netloc})")
    
    for a in soup.find_all('a', href=True):
        url = urljoin(base_url, a['href'])
        parsed_url = urlparse(url)
        path_lower = parsed_url.path.lower()
        
        # Must be on an allowed domain
        if parsed_url.netloc not in allowed_domains:
            continue
            
        # SKIP non-English content
        if any(p in path_lower for p in non_en_patterns):
            continue
            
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

async def crawl_rhel_book(hub_url: str, max_pages: int = 50) -> List[Document]:
    """
    Crawls a documentation book starting from a hub URL.
    """
    all_docs = []
    try:
        async with AsyncWebCrawler() as crawler:
            print(f"[bold blue]Step 1:[/bold blue] Fetching hub page: {hub_url}")
            result = await crawler.arun(url=hub_url, wait_for="body")
            
            if not result.success:
                print(f"[bold red]Crawl Error:[/bold red] Failed to fetch hub: {result.error_message}")
                if "Playwright" in result.error_message:
                    print("[yellow]Hint: Try running 'playwright install'[/yellow]")
                return []
                
            final_url = result.url
            all_docs.append(Document(text=result.markdown, metadata={"source": final_url, "type": "web"}))
            
            links = extract_links(result.html, final_url)
            if len(links) <= 1:
                links = extract_links_relaxed(result.html, final_url)
            
            content_links = [l for l in links if any(x in l for x in ["/html/", ".html", "assembly_", "con_", "ref_", "proc_"])]
            links_to_crawl = [l for l in (content_links or links) if l != final_url and l != hub_url][:max_pages]
            
            print(f"[bold blue]Step 2:[/bold blue] Found {len(links_to_crawl)} potential content pages.")
            
            for i in range(0, len(links_to_crawl), 5):
                batch = links_to_crawl[i:i+5]
                print(f"Batch {i//5 + 1}: Crawling {len(batch)} pages...")
                try:
                    tasks = [crawler.arun(url=url, wait_for="body", timeout=60000) for url in batch]
                    batch_results = await asyncio.gather(*tasks)
                    for j, res in enumerate(batch_results):
                        if res.success:
                            all_docs.append(Document(text=res.markdown, metadata={"source": batch[j], "type": "web"}))
                            print(f" - [green]OK:[/green] {batch[j]} ({len(res.markdown)} chars)")
                        else:
                            print(f" - [red]FAIL:[/red] {batch[j]} ({res.error_message[:50]}...)")
                except Exception as batch_e:
                    print(f"[yellow]Warning:[/yellow] Batch {i//5 + 1} failed: {batch_e}")
                
                if i + 5 < len(links_to_crawl):
                    await asyncio.sleep(2)
    except Exception as e:
        print(f"[bold red]Critical Crawler Failure:[/bold red] {e}")
        
    return all_docs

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
