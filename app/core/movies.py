from typing import List
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Movie(Base):
    __tablename__ = "movies"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    year = Column(Integer, nullable=False)
    rating = Column(Float, nullable=False)
    description = Column(String, nullable=True)

engine = create_engine("sqlite:///movies.db")
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

def get_all_movies():
    return session.query(Movie).all()

def get_movie_by_id(movie_id: int):
    return session.query(Movie).filter(Movie.id == movie_id).first()

def create_movie(movie_data: dict):
    movie = Movie(**movie_data)
    session.add(movie)
    session.commit()
    session.refresh(movie)
    return movie

def update_movie(movie: Movie):
    session.commit()
    return movie

def delete_movie(movie_id: int):
    session.query(Movie).filter(Movie.id == movie_id).delete()
    session.commit()
    return True 