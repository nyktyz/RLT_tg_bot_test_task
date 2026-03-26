from fastapi import FastAPI
# from prometheus_fastapi_instrumentator import Instrumentator 
from prometheus_client import make_asgi_app 

from sdvor_agent_test_task.router import (
    agent_router, creators_router, videos_router
)

from sdvor_agent_test_task.metrics.setup_metrics import setup_metrics

app = FastAPI()

# Setup metrics before app starts
setup_metrics(app)
# metrics_app = make_asgi_app()


# app.mount("/metrics", metrics_app)
# instrumentator = Instrumentator().instrument(app)


# @app.on_event("startup")
# async def _startup():
#     # instrumentator.expose(app)
#     pass


app.include_router(agent_router)
app.include_router(creators_router)
app.include_router(videos_router)

