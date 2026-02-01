from pydantic import BaseModel
from typing import Optional

class MovieBase(BaseModel):
    title: str
    year: int
    rating: float
    description: Optional[str] = None

class MovieCreate(MovieBase):
    pass

class Movie(MovieBase):
    id: int

    class Config:
        from_attributes = True
