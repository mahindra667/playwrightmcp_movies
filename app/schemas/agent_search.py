from typing import List
from pydantic import BaseModel


class AgentLink(BaseModel):
    title: str
    url: str


class AgentWikipediaResponse(BaseModel):
    movie: str
    summary: str
    links: List[AgentLink]
