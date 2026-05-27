# app/celery_app.py
from celery import Celery

# Redis as broker and backend
REDIS_BROKER_URL = "redis://localhost:6379/0"
REDIS_RESULT_URL = "redis://localhost:6379/1"

celery_app = Celery(
    "app",
    broker=REDIS_BROKER_URL,
    backend=REDIS_RESULT_URL,
)

# Optional: routes / queues (can be customized)
# celery_app.conf.task_routes = {
#     "app.tasks.*": {"queue": "pan_queue"},
# }
celery_app.autodiscover_tasks(["app"])
# celery_app.conf.task_always_eager = True  # tasks run synchronously in the same process
# celery_app.conf.task_eager_propagates = True  # propagate exceptions so you see true errors immediately
# task_always_eager = True
