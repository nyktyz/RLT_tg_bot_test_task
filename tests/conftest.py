import time

import asyncio
import pytest
from uuid import uuid4
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session, close_all_sessions
from sqlalchemy.pool import StaticPool
from sqlalchemy_utils import database_exists, create_database, drop_database
from psycopg2.errors import ObjectInUse
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport

from sdvor_agent_test_task.main import app
from sdvor_agent_test_task.settings import settings
from sdvor_agent_test_task.database import Base, get_db_session
from sdvor_agent_test_task.creators import models as creators_models


@pytest.fixture(scope="session")
def engine():
    if settings.database_settings.test:
        test_url = settings.database_settings.url.set(database=f"{settings.database_settings.db}_test")
        if not database_exists(test_url):
            create_database(test_url)
        engine = create_engine(test_url)
    else:
        raise ValueError(
            "TEST environment variable must be set to 'true' for testing. "
        )

    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    drop_database(test_url)


@pytest.fixture(scope="session")
def session_factory(engine):
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session(session_factory, engine):
    Base.metadata.create_all(bind=engine)

    session = session_factory()
    try:
        for table in reversed(Base.metadata.sorted_tables):
            session.execute(table.delete())
        session.commit()

        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db_session] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="function")
async def async_client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db_session] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://0.0.0.0:8000") as async_test_client:
        yield async_test_client


@pytest.fixture(scope="function")
def sample_creator(db_session):
    creator = creators_models.Creators(id=uuid4(), name="Test Creator")
    db_session.add(creator)
    db_session.commit()
    db_session.refresh(creator)
    return creator


@pytest.fixture(scope="function")
def multiple_creators(db_session):
    creators = []
    for i in range(3):
        creator = creators_models.Creators(id=uuid4(), name=f"Test Creator {i+1}")
        db_session.add(creator)
        creators.append(creator)
    db_session.commit()
    for creator in creators:
        db_session.refresh(creator)
    return creators