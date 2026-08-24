from app import create_app, db
import sqlite3

def migrate():
    conn = sqlite3.connect('instance/anpr.db')
    cursor = conn.cursor()
    
    columns = [
        ("owner_name", "VARCHAR(100)"),
        ("vehicle_type", "VARCHAR(50)"),
        ("rto", "VARCHAR(50)"),
        ("registration_date", "DATE"),
        ("remarks", "TEXT"),
        ("updated_at", "DATETIME")
    ]
    
    for col, dtype in columns:
        try:
            cursor.execute(f"ALTER TABLE vehicle ADD COLUMN {col} {dtype}")
            print(f"Added {col}")
        except Exception as e:
            print(f"Skipped {col}: {e}") # Likely already exists
            
    conn.commit()
    conn.close()

if __name__ == '__main__':
    migrate()
