from app import create_app, db
import sqlite3

def migrate():
    conn = sqlite3.connect('instance/anpr.db')
    cursor = conn.cursor()
    
    columns = [
        ("expiry_timestamp", "DATETIME"),
        ("response_timestamp", "DATETIME"),
        ("token", "VARCHAR(100)")
    ]
    
    for col, dtype in columns:
        try:
            cursor.execute(f"ALTER TABLE approval ADD COLUMN {col} {dtype}")
            print(f"Added {col}")
        except Exception as e:
            print(f"Skipped {col}: {e}")
            
    conn.commit()
    conn.close()

if __name__ == '__main__':
    migrate()
