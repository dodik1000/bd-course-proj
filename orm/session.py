from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from config import SQL_SERVER, SQL_DATABASE, SQL_DRIVER, TRUSTED_CONNECTION


def build_connection_url():
    query = {"driver": SQL_DRIVER}
    if TRUSTED_CONNECTION:
        query["trusted_connection"] = "yes"

    return URL.create(
        "mssql+pyodbc",
        host=SQL_SERVER,
        database=SQL_DATABASE,
        query=query
    )


engine = create_engine(build_connection_url(), echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_session():
    return SessionLocal()
