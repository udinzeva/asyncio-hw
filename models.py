import os

from dotenv import load_dotenv
from sqlalchemy import URL, Column, String, Integer
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import DeclarativeBase


load_dotenv()

DATABASE_URL = URL.create(
    drivername='postgresql+asyncpg',
    username='starwars',
    password=os.environ['DB_PASSWORD'],
    host='127.0.0.1',
    port='5433',
    database='starwars'
)

engine = create_async_engine(DATABASE_URL)


class Base(DeclarativeBase):
    pass

class SwapiPeople(Base):
    __tablename__ = 'people'

    id = Column(String, primary_key=True)
    birth_year = Column(String)
    eye_color = Column(String)
    films = Column(String)
    gender = Column(String)
    hair_color = Column(String)
    height = Column(String)
    homeworld = Column(String)
    mass = Column(String)
    name = Column(String)
    skin_color = Column(String)
    starships = Column(String)
    vehicles = Column(String)
    