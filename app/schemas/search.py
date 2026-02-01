from typing import List
from pydantic import BaseModel

class SearchResult(BaseModel):
    title: str
    url: str

class WikipediaSearchResponse(BaseModel):
    movie: str
    screenshot_path: str
    results: List[SearchResult]
