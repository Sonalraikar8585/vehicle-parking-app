# backend/celery_instance.py

from celery import Celery

celery = Celery(__name__)
