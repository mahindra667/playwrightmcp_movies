from pathlib import Path
from typing import List
import asyncio
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
from app.schemas.search import WikipediaSearchResponse, SearchResult

_executor = ThreadPoolExecutor(max_workers=2)

def _search_movie_sync(movie_title: str) -> WikipediaSearchResponse:
    """Synchronous function to run Playwright in a thread"""
    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(f"https://en.wikipedia.org/wiki/{movie_title.replace(' ', '_')}", wait_until="domcontentloaded", timeout=30000)
        
        try:
            page.wait_for_selector("h1.firstHeading", timeout=10000)
        except Exception:
            pass
        
        page.wait_for_timeout(1000)
       
        screenshot_path = results_dir / f"{movie_title.replace(' ', '_')}_results.png"
        screenshot_success = False
        try:
            page.screenshot(path=str(screenshot_path), timeout=30000)
            screenshot_success = True
        except Exception as e:
            screenshot_success = False
            print(f"Screenshot failed: {e}")
        
        results: List[SearchResult] = []
        url = page.url
        
        try:
            title_el = page.query_selector("h1.firstHeading")
            if title_el:
                title = title_el.inner_text().strip()
                if title and url:
                    results.append(SearchResult(title=title, url=url))
        except Exception:
            pass
        
        try:
            link_items = page.query_selector_all("#bodyContent a[href^='/wiki/']")
            seen_urls = set()
            if url:
                seen_urls.add(url)
            
            for link in link_items[:10]:  
                try:
                    link_title = link.inner_text().strip()
                    href = link.get_attribute("href")
                    if href and link_title and len(link_title) > 3:
                        if href.startswith("/wiki/"):
                            full_url = f"https://en.wikipedia.org{href}"
                        else:
                            full_url = href
                        
                        if full_url not in seen_urls and link_title:
                            seen_urls.add(full_url)
                            results.append(SearchResult(title=link_title, url=full_url))
                            if len(results) >= 5:
                                break
                except Exception:
                    continue
        except Exception:
            pass
        
        browser.close()
    final_screenshot_path = str(screenshot_path) if screenshot_success else "Screenshot unavailable"
    
    return WikipediaSearchResponse(
        movie=movie_title, 
        screenshot_path=final_screenshot_path, 
        results=results
        )

async def search_movie_on_wikipedia(movie_title: str) -> WikipediaSearchResponse:
    """Async wrapper that runs sync Playwright in a thread pool"""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, _search_movie_sync, movie_title)
