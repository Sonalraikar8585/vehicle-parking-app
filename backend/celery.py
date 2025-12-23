# backend/celery_app.py
from celery import Celery
import os

def make_celery(app_name=__name__):
    return Celery(
        app_name,
        broker='redis://localhost:6380/0',
        backend='redis://localhost:6380/0'
    )

celery_app = make_celery()
