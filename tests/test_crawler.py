import pytest
import asyncio
from src.ingestion.crawler import clean_html, fetch_rhel_page

def test_clean_html_basic():
    raw_html = "<html><body><h1>Title</h1><p>Some text. <b>Bold</b></p></body></html>"
    expected = "Title\nSome text.\nBold"
    assert clean_html(raw_html).strip() == expected

def test_clean_html_empty():
    assert clean_html("") == ""
    assert clean_html(None) == ""

def test_clean_html_malformed():
    malformed = "<html><body><script>Bad</script>Invalid<p>Text"
    result = clean_html(malformed)
    assert "Bad" not in result
    assert "Invalid" in result
    assert "Text" in result

@pytest.mark.asyncio
async def test_fetch_rhel_page_success(mocker):
    mock_crawler = mocker.patch('src.ingestion.crawler.AsyncWebCrawler')
    instance = mock_crawler.return_value.__aenter__.return_value
    instance.arun.return_value = type('obj', (object,), {'success': True, 'markdown': '# RHEL Page\nContent'})()
    
    result = await fetch_rhel_page("https://example.com")
    assert "# RHEL Page" in result
    assert "Content" in result

@pytest.mark.asyncio
async def test_fetch_rhel_page_failure(mocker):
    mock_crawler = mocker.patch('src.ingestion.crawler.AsyncWebCrawler')
    instance = mock_crawler.return_value.__aenter__.return_value
    # Simulate a failed crawl
    instance.arun.return_value = type('obj', (object,), {'success': False, 'error_message': 'Timeout'})()
    
    result = await fetch_rhel_page("https://example.com")
    assert result == ""

@pytest.mark.asyncio
async def test_fetch_rhel_page_exception(mocker):
    mock_crawler = mocker.patch('src.ingestion.crawler.AsyncWebCrawler')
    instance = mock_crawler.return_value.__aenter__.return_value
    instance.arun.side_effect = Exception("Network Connection Failed")
    
    result = await fetch_rhel_page("https://example.com")
    assert result == ""
