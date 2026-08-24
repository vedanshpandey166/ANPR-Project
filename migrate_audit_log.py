from app import create_app, db
import sqlite3

def migrate():
    conn = sqlite3.connect('instance/anpr.db')
    cursor = conn.cursor()
    
    columns = [
        ("actor_type", "VARCHAR(20)"),
        ("target_entity", "VARCHAR(50)"),
        ("target_id", "VARCHAR(50)")
    ]
    
    for col, dtype in columns:
        try:
            cursor.execute(f"ALTER TABLE audit_log ADD COLUMN {col} {dtype}")
            print(f"Added {col}")
        except Exception as e:
            print(f"Skipped {col}: {e}")
            
    conn.commit()
    conn.close()

if __name__ == '__main__':
    migrate()
