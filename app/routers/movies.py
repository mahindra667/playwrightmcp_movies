from fastapi import APIRouter, HTTPException, Query
from typing import List

from app.schemas.movie import Movie, MovieCreate
from app.core.movies import get_movie_by_id, create_movie, get_all_movies
from app.services.playwright_wikipedia import search_movie_on_wikipedia
from app.services.agent_movies import agent_search_wikipedia
from app.schemas.search import WikipediaSearchResponse
from app.schemas.agent_search import AgentWikipediaResponse


router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("/", response_model=List[Movie])
def get_movies():
    movies = get_all_movies()
    return [Movie.model_validate(movie) for movie in movies]


@router.get("/search_wikipedia", response_model=WikipediaSearchResponse)
async def search_movie_wikipedia(
    q: str = Query(..., description="Movie title to search on Wikipedia")
):
    return await search_movie_on_wikipedia(q)


@router.get(
    "/agent_search",
    response_model=AgentWikipediaResponse,
)
async def agent_search_movie_wikipedia(
    q: str = Query(
        ...,
        description=(
            "Movie title or natural-language query to search on Wikipedia "
            "using an AI agent (LangGraph + MCP)."
        ),
    )
):
    """
    AI path:
    - LangGraph agent calls MCP `search_wikipedia_movie` tool.
    - LLM summarizes the movie and picks 3 best related links.
    """
    raw = await agent_search_wikipedia(q)
    return AgentWikipediaResponse(**raw)


@router.get("/{id}", response_model=Movie)
def get_movie(id: int):
    movie = get_movie_by_id(id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return Movie.model_validate(movie)


@router.post("/", response_model=Movie, status_code=201)
def create_movie_endpoint(movie_in: MovieCreate):
    movie_orm = create_movie(movie_in.model_dump())
    return Movie.model_validate(movie_orm)
