from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from app.routers.movies import router as movies_router

app = FastAPI(
    title="Movie Info API",
    description="A simple API for movie information",
)

app.include_router(movies_router)


@app.get("/", response_class=HTMLResponse)
def index():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Movie Info API</title>
    </head>
    <body>
        <h1>Movie Info API</h1>
        <p>This is a simple API for movie information with Wikipedia search via Playwright and an AI agent (LangGraph + MCP).</p>

        <button onclick="loadMovies()">Load Movies</button>
        <button onclick="loadMovie1()">Load Movie 1</button>

        <h2>Add Movie (JSON)</h2>
        <textarea id="movie-json" rows="6" cols="60">
{
  "title": "New Movie",
  "year": 2025,
  "rating": 8.5,
  "description": "Some description"
}
        </textarea><br>
        <button onclick="createMovie()">Create Movie</button>

        <h2>Wikipedia Movie Search (Playwright)</h2>
        <input id="search-query" value="The Dark Knight" />
        <button onclick="searchWikipedia()">Search on Wikipedia (direct)</button>
        <button onclick="agentSearchWikipedia()">Search on Wikipedia (AI agent)</button>

        <h2>Results</h2>
        <pre id="results"></pre>

        <script>
        async function loadMovies() {
            const res = await fetch('/movies');
            const data = await res.json();
            document.getElementById('results').textContent =
                JSON.stringify(data, null, 2);
        }

        async function loadMovie1() {
            const res = await fetch('/movies/1');
            const data = await res.json();
            document.getElementById('results').textContent =
                JSON.stringify(data, null, 2);
        }

        async function createMovie() {
            const bodyText = document.getElementById('movie-json').value;
            let json;
            try {
                json = JSON.parse(bodyText);
            } catch (e) {
                alert('Invalid JSON');
                return;
            }

            const res = await fetch('/movies', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(json)
            });

            const data = await res.json();
            document.getElementById('results').textContent =
                JSON.stringify(data, null, 2);
        }

        async function searchWikipedia() {
            const q = document.getElementById('search-query').value;
            const res = await fetch('/movies/search_wikipedia?q=' + encodeURIComponent(q));
            const data = await res.json();
            document.getElementById('results').textContent =
                JSON.stringify(data, null, 2);
        }

        async function agentSearchWikipedia() {
            const q = document.getElementById('search-query').value;
            const res = await fetch('/movies/agent_search?q=' + encodeURIComponent(q));
            const data = await res.json();
            document.getElementById('results').textContent =
                JSON.stringify(data, null, 2);
        }
        </script>
    </body>
    </html>
    """
    return html

#run 
#uvicorn main:app --reload
