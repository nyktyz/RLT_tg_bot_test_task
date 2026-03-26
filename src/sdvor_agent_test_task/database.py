from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from sdvor_agent_test_task.settings import settings


class Base(DeclarativeBase):
    ...


engine = create_engine(settings.database_settings.url)


def get_db_session():
    try:
        Session = sessionmaker(bind=engine, autoflush=False)
        with Session() as session:
            yield session
    finally:
        session.close()
        