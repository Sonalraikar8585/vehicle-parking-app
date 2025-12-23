from app import app, db
from models import User

with app.app_context():
    # Create tables if they don't exist
    db.create_all()

    # Check if an admin user already exists
    existing_admin = User.query.filter_by(is_superuser=True).first()

    if not existing_admin:
        # Create a new admin user
        admin = User(
            username='admin',
            role='admin',
            is_superuser=True
        )
        # Use the password setter to hash the password
        admin.password = 'admin123'

        db.session.add(admin)
        db.session.commit()
        print("Admin created with username='admin' and password='admin123'")
    else:
        print("Admin already exists. Skipping creation.")
