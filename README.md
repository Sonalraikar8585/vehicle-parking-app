# vehicle_parking_may25_mad2
It is a multi-user app (one requires an administrator and other users) that manages different parking lots, parking spots and parked vehicles.

#  Vehicle Parking App - V2

A multi-user smart 4-wheeler parking management system with separate roles for admin and users.  
This app handles parking lot management, vehicle bookings, email reminders, frontend/backend integration, and async task processing.

---

##  Tech Stack

- **Backend**: Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Celery, Redis
- **Frontend**: Vue.js, Bootstrap
- **Database**: SQLite
- **Async Tasks**: Celery + Redis
- **Email Service**: MailHog (local testing)

---

##  Features

- User registration and login with JWT
- Admin dashboard to manage parking lots and view reports
- Users can book parking slots
- Email reminders for upcoming bookings
- Scheduled monthly reports
- Async tasks with Celery
- Real-time frontend updates with Vue

---

##  Setup Instructions

###  1. Clone the Repository

```bash
git clone https://github.com/22f3002469/vehicle_parking_may25_mad2.git
cd vehicle_parking_may25_mad2

backend :

python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python create_db.py
python app.py

 3. MailHog Setup (for email testing)
bash
Copy
Edit
cd C:\Users\dell3593\mailhog
.\mailhog.exe

4. Celery + Redis (Async Tasks)
Make sure Redis server is running.
Then open two new terminals and run:

bash
Copy
Edit
# Terminal 1 - Celery Worker
celery -A celery_app.celery worker --loglevel=info --pool=solo
bash
Copy
Edit
# Terminal 2 - Celery Beat Scheduler
celery -A celery_app.celery beat --loglevel=info
 5. Frontend Setup (Vue)
bash
Copy
Edit
npm install   # (only once)
npm run dev
Visit the frontend at: http://localhost:5173

 Useful URLs
Description	URL
MailHog Inbox	http://localhost:8025
Monthly Report Test API	http://localhost:5000/test/monthly-report
Vue Frontend (Dev)	http://localhost:5173
