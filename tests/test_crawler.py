import pytest
import asyncio
from src.ingestion.crawler import clean_html, fetch_rhel_page

def test_clean_html():
    raw_html = "<html><body><h1>Title</h1><p>Some text. <b>Bold</b></p></body></html>"
    # Adjusted expectation based on simple bs4 behavior
    expected = "Title\nSome text.\nBold"
    assert clean_html(raw_html).strip() == expected

@pytest.mark.asyncio
async def test_fetch_rhel_page_integration(mocker):
    # Mocking crawl4ai's AsyncWebCrawler
    mock_crawler = mocker.patch('src.ingestion.crawler.AsyncWebCrawler')
    instance = mock_crawler.return_value.__aenter__.return_value
    instance.arun.return_value = type('obj', (object,), {'markdown': '# RHEL Page\nContent'})()
    
    result = await fetch_rhel_page("https://example.com")
    
    assert "# RHEL Page" in result
    assert "Content" in result
