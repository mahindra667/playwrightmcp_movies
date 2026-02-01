from pathlib import Path
from typing import List

from fastmcp import FastMCP  
from playwright.async_api import async_playwright

from app.schemas.search import WikipediaSearchResponse, SearchResult

mcp = FastMCP("MoviesMCP")

@mcp.tool
async def search_wikipedia_movie(movie_title: str) -> dict:
    """
    Search Wikipedia for a movie and return structured results
    (title, url, related links, screenshot path).
    """
    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto(
            f"https://en.wikipedia.org/wiki/{movie_title.replace(' ', '_')}",
            wait_until="domcontentloaded",
            timeout=30000,
        )

        main_title = None
        try:
            h1 = await page.query_selector("h1.firstHeading")
            if h1:
                main_title = (await h1.inner_text()).strip()
        except Exception:
            pass

        url = page.url
        results: List[SearchResult] = []

        if main_title and url:
            results.append(SearchResult(title=main_title, url=url))

        try:
            link_items = await page.query_selector_all("#bodyContent a[href^='/wiki/']")
            seen_urls = {url} if url else set()

            for link in link_items[:10]:
                try:
                    link_title = (await link.inner_text()).strip()
                    href = await link.get_attribute("href")
                    if not href or not link_title or len(link_title) <= 3:
                        continue

                    if href.startswith("/wiki/"):
                        full_url = f"https://en.wikipedia.org{href}"
                    else:
                        full_url = href

                    if full_url in seen_urls:
                        continue

                    seen_urls.add(full_url)
                    results.append(SearchResult(title=link_title, url=full_url))

                    if len(results) >= 5:
                        break
                except Exception:
                    continue
        except Exception:
            pass

        screenshot_path = results_dir / f"{movie_title.replace(' ', '_')}_results.png"
        screenshot_success = False
        try:
            await page.screenshot(path=str(screenshot_path), full_page=False, timeout=30000)
            screenshot_success = True
        except Exception:
            screenshot_success = False

        await browser.close()

    final_screenshot_path = str(screenshot_path) if screenshot_success else "Screenshot unavailable"

    response = WikipediaSearchResponse(
        movie=movie_title,
        screenshot_path=final_screenshot_path,
        results=results,
    )
    return response.model_dump()

if __name__ == "__main__":
    mcp.run(transport="stdio")
