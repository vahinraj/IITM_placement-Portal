from app import app
from models import db, User

with app.app_context():
    db.create_all()

    # create admin if not exists
    admin = User.query.filter_by(email="admin@admin.com").first()
    if not admin:
        admin = User(
            name="Admin",
            email="admin@admin.com",
            password="admin123",
            role="admin",
            approved=True
        )
        db.session.add(admin)
        db.session.commit()

    print("Database initialized")