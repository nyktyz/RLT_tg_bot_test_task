import json
from typing import Callable
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy import select, func

from prometheus_client import Gauge
from prometheus_fastapi_instrumentator.metrics import Info

from sdvor_agent_test_task.database import engine
from sdvor_agent_test_task.creators import models as creators_models


def current_active_creators_metric() -> Callable[[Info], None]:

    METRIC = Gauge(
        name="current_active_creators",
        documentation="number of active video creators",
        # labelnames=["current_active_creators"]
    )

    SessionLocal = sessionmaker(bind=engine, autoflush=False)
    with SessionLocal() as session:
        creators_count = session.scalar(
            select(func.count()).select_from(creators_models.Creators)
        )
        METRIC.set(creators_count)

    def instrumentation(info: Info) -> None:

        url = info.request.url
        if "creators/create" in str(info.request.url):
            METRIC.inc()

        if "creators/delete" in str(info.request.url):
            METRIC.dec()

    return instrumentation




def current_active_creators_metric() -> Callable[[Info], None]:

    METRIC = Gauge(
        name="current_active_creators",
        documentation="number of active video creators",
        # labelnames=["current_active_creators"]
    )

    SessionLocal = sessionmaker(bind=engine, autoflush=False)
    with SessionLocal() as session:
        creators_count = session.scalar(
            select(func.count()).select_from(creators_models.Creators)
        )
        METRIC.set(creators_count)

    def instrumentation(info: Info) -> None:

        url = info.request.url
        if "creators/create" in str(info.request.url):
            METRIC.inc()

        if "creators/delete" in str(info.request.url):
            METRIC.dec()

    return instrumentation


