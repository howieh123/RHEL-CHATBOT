import asyncio
from src.ingestion.crawler import AsyncWebCrawler, extract_links, urlparse, urljoin
from bs4 import BeautifulSoup

async def test_links(url):
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url=url)
        if result.success:
            print(f"Successfully fetched: {result.url}")
            final_url = result.url
            
            # Use the ACTUAL function from the crawler module
            links = extract_links(result.html, final_url)
            
            print(f"\nFinal Result: Found {len(links)} matches.")
            for l in links[:15]:
                print(f" - {l}")
        else:
            print(f"Failed to fetch: {result.error_message}")

if __name__ == "__main__":
    url = "https://access.redhat.com/documentation/en-us/red_hat_enterprise_linux/8"
    asyncio.run(test_links(url))
