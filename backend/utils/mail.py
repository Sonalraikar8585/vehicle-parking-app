# backend/utils/mail.py

from flask_mail import Message
from ext import mail

def send_email(subject, recipients, body=None, html=None):
    msg = Message(subject=subject, recipients=recipients, body=body, html=html)
    mail.send(msg)
