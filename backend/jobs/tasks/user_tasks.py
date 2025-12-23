from backend.celery import celery_app
from flask import current_app
from models import db, User
from datetime import datetime
import os, csv

@celery_app.task
def export_user_csv_task():
    export_folder = os.path.join(current_app.root_path, 'exports')
    os.makedirs(export_folder, exist_ok=True)

    filename = f"users_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    file_path = os.path.join(export_folder, filename)

    users = User.query.all()

    with open(file_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['ID', 'Username', 'Email'])
        for u in users:
            writer.writerow([u.id, u.username, u.email])

    return {'status': 'completed', 'file': file_path}
