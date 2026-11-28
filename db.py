from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from config import Config


engine = create_engine(
    Config.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=1800,
)


def database_available():
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
        return True
    except OperationalError:
        return False
