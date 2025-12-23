# backend/app.py
from app_factory import create_app
# backend/app_factory.py
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail

db = SQLAlchemy()
mail = Mail()

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
  

  
from flask import Flask
from flask_cors import CORS

app = Flask(__name__)

# Enable CORS globally
CORS(app, supports_credentials=True)

# OR, enable for specific origin
# CORS(app, resources={r"/api/*": {"origins": "http://localhost:5173"}}, supports_credentials=True)
@app.route('/trigger-reminder')
def trigger_reminder():
    from backend.tasks.reminders import send_daily_reminders
    send_daily_reminders.delay()
    return "Reminder task started!"
