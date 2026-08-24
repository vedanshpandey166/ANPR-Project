from app import create_app, db
from app.models import AuditLog, User
from sqlalchemy import inspect

app = create_app()

with app.app_context():
    print("Checking AuditLog Schema...")
    inspector = inspect(db.engine)
    columns = inspector.get_columns('audit_log')
    user_id_col = next((c for c in columns if c['name'] == 'user_id'), None)
    
    if user_id_col:
        print(f"user_id Column: {user_id_col}")
        print(f"Nullable: {user_id_col['nullable']}")
    else:
        print("user_id column NOT FOUND!")

    print("\nAttempting to create AuditLog with user_id=None...")
    try:
        log = AuditLog(user_id=None, actor_type='SYSTEM', action='DEBUG_TEST', target_entity='TEST', target_id='0', details='Test')
        db.session.add(log)
        db.session.commit()
        print("SUCCESS: Created AuditLog with user_id=None")
    except Exception as e:
        print(f"FAILURE: {e}")
