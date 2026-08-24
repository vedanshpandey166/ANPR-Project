import sqlite3
import os

db_path = os.path.join('instance', 'anpr.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # 1. Start transaction
    cursor.execute("BEGIN TRANSACTION;")
    
    # 2. Get current table structure to ensure we don't lose anything
    cursor.execute("PRAGMA table_info(vehicle)")
    columns = cursor.fetchall()
    col_names = [c[1] for c in columns]
    print(f"Current columns: {col_names}")

    # 3. Create a temporary table with the NEW schema
    # (driver_email is now nullable)
    # We'll define the full schema based on models.py
    cursor.execute("""
    CREATE TABLE vehicle_new (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        number_plate VARCHAR(20) NOT NULL UNIQUE,
        owner_id INTEGER REFERENCES user (id),
        driver_name VARCHAR(100) NOT NULL,
        driver_phone VARCHAR(20) NOT NULL,
        vehicle_type VARCHAR(50),
        brand_model VARCHAR(100),
        color VARCHAR(50),
        id_type VARCHAR(50),
        id_reference VARCHAR(50),
        status VARCHAR(20) DEFAULT 'approved',
        created_at DATETIME,
        driver_email VARCHAR(120), -- This is now NULLABLE
        driver_email_verified BOOLEAN DEFAULT 1
    );
    """)

    # 4. Copy data from old to new
    # We need to map columns carefully. 
    # Old table might have different columns depending on when it was created.
    # We'll use the column names we found.
    intersecting_cols = [c for c in col_names if c in ['id', 'number_plate', 'owner_id', 'driver_name', 'driver_phone', 'vehicle_type', 'brand_model', 'color', 'id_type', 'id_reference', 'status', 'created_at', 'driver_email', 'driver_email_verified']]
    cols_str = ", ".join(intersecting_cols)
    
    cursor.execute(f"INSERT INTO vehicle_new ({cols_str}) SELECT {cols_str} FROM vehicle;")
    
    # 5. Drop old table
    cursor.execute("DROP TABLE vehicle;")
    
    # 6. Rename new table
    cursor.execute("ALTER TABLE vehicle_new RENAME TO vehicle;")
    
    conn.commit()
    print("Migration successful: driver_email is now nullable.")

except Exception as e:
    conn.rollback()
    print(f"Migration failed: {e}")
finally:
    conn.close()
