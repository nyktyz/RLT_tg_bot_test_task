from prometheus_fastapi_instrumentator import Instrumentator, metrics

from sdvor_agent_test_task.metrics.current_active_creatros import current_active_creators_metric


def setup_metrics(app):
    instrumentator = Instrumentator()
    instrumentator.add(current_active_creators_metric())
    instrumentator.instrument(app)
    instrumentator.expose(app)


