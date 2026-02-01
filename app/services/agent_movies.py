import os
import json
from functools import lru_cache

from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI


@lru_cache(maxsize=1)
def _get_client() -> MultiServerMCPClient:
    return MultiServerMCPClient(
        {
            "movies": {
                "transport": "stdio",
                "command": "python",
                "args": ["-m", "app.services.mcp_movies"],
            }
        }
    )


async def get_movies_agent():
    client = _get_client()
    tools = await client.get_tools()

    llm = ChatOpenAI(
        api_key=os.getenv("OPENAI_API_KEY", "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6ImtWMlZwX3lsQXFudGwwT0hQWVRoUVk3VTFPUSJ9.eyJhdWQiOiI3NDY2NzkyZC02NTZmLTNhMzAtMzAzOS02MTMwMzQzODMxMzYiLCJleHAiOjM3MTcxMjY2MDUsImlhdCI6MTc1NzU3NDYwNSwiaXNzIjoidHJ1ZWZvdW5kcnkuY29tIiwic3ViIjoiY21mZjJqZ3dtMjg1MDAxcm04OTFlZWNlaiIsImp0aSI6Ijc0NzFmMjY1LWM0ZDUtNDBjNS1iYzk5LWYxOTI5OGI2ZDhlYyIsInN1YmplY3RTbHVnIjoiZGVmYXVsdC1jbWNvenR0emNiNmdjMDFvdDE4NjAwNHZkIiwidXNlcm5hbWUiOiJkZWZhdWx0LWNtY296dHR6Y2I2Z2MwMW90MTg2MDA0dmQiLCJ1c2VyVHlwZSI6InNlcnZpY2VhY2NvdW50Iiwic3ViamVjdFR5cGUiOiJzZXJ2aWNlYWNjb3VudCIsInRlbmFudE5hbWUiOiJ0ZnktZW8iLCJyb2xlcyI6W10sImFwcGxpY2F0aW9uSWQiOiI3NDY2NzkyZC02NTZmLTNhMzAtMzAzOS02MTMwMzQzODMxMzYifQ.T6KP85f77uH-9jrQ5CclXWsX9T9p_EANqq0ATI5rlzTVsWpjgUUEW7N1MVdT2-ie-O9H8s4cGRkm-TIHAfnH68h0CJIG0Sm7SPe7ZtqeGoERSjQpMxkCih88A0nlRLUkQGVPpRyV-GM-UjKGkF6if7vxoFySy0zXyBUEln07xhGfqgwBeg7s7hr4pVn8eWPDulKFetL53dhc3ctkDOMh1dv9uXKdOQ5UnD4kw7AbFkivPSV21ypkh8f7GlHoiBKNxBYTf877vvKt01nWigvQEs5b5N0hjtNfVh_murwk61YZjauNRVBdSay380BL-XkJEWgghDCBgNHc_w4qGPZ39g"),
        base_url="https://gateway.truefoundry.ai",
        model="openai-main/gpt-4-turbo",
        temperature=0,
    )

    return create_react_agent(llm, tools)


async def agent_search_wikipedia(movie_title: str):
    """
    Ask the agent to:
    - Call `search_wikipedia_movie` MCP tool.
    - Read its JSON (movie, screenshot_path, results).
    - Produce a new JSON: { movie, summary, links: [{title, url}, ...] }.
    """
    agent = await get_movies_agent()

    prompt = (
        "You are an assistant that can call the `search_wikipedia_movie` tool.\n"
        f"1. Call `search_wikipedia_movie` with movie_title = '{movie_title}'.\n"
        "2. From the tool's JSON response, read:\n"
        "   - movie (string)\n"
        "   - results (list of {title, url})\n"
        "3. Visit the main article info provided by the tool and write a concise "
        "   2–3 sentence summary of the movie.\n"
        "4. Choose the 3 most relevant related links from `results`.\n"
        "5. Return ONLY a JSON object with this exact shape:\n"
        "{\n"
        '  \"movie\": string,\n'
        '  \"summary\": string,\n'
        '  \"links\": [\n'
        '    {\"title\": string, \"url\": string},\n'
        '    {\"title\": string, \"url\": string},\n'
        '    {\"title\": string, \"url\": string}\n'
        "  ]\n"
        "}\n"
        "Do not include any extra keys or text outside this JSON."
    )

    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": prompt}]}
    )

    messages = result.get("messages") or []
    if not messages:
        return {
            "movie": movie_title,
            "summary": "No information available.",
            "links": [],
        }

    last_msg = messages[-1]
    content = last_msg.content  # AIMessage.content

    if isinstance(content, str):
        try:
            return json.loads(content)
        except Exception:
            return {
                "movie": movie_title,
                "summary": "Failed to parse agent response.",
                "links": [],
            }

    try:
        text_parts = []
        for part in content:
            if isinstance(part, str):
                text_parts.append(part)
            elif isinstance(part, dict) and "text" in part:
                text_parts.append(part["text"])
        text = "".join(text_parts)
        return json.loads(text)
    except Exception:
        return {
            "movie": movie_title,
            "summary": "Failed to parse agent response.",
            "links": [],
        }
