from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    emails = ["vedanshpandey166@gmail.com", "vedanshpandey33@gmail.com"]
    for email in emails:
        user = User.query.filter_by(email=email).first()
        if user:
            db.session.delete(user)
            print(f"Deleted user {email}")
        else:
            print(f"User {email} not found")
    
    db.session.commit()
