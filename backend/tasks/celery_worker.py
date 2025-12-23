from celery import Celery
from config import Config

celery = Celery(
    'vehicle_parking',
    broker=Config.CELERY_BROKER_URL,
    backend=Config.CELERY_RESULT_BACKEND
)

@celery.task
def sample_task():
    return "This is a test task"
