import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, Session

load_dotenv()

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    host="localhost",
    port=5432,
    database=os.getenv("POSTGRES_DB"),
)

engine = create_engine(database_url, pool_pre_ping=True)


class Base(DeclarativeBase):
    pass


def get_db():
    with Session(engine) as session:
        yield session


def check_db_connection():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))