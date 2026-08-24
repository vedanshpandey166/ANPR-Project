from app import create_app, db
import sqlite3

def migrate():
    conn = sqlite3.connect('instance/anpr.db')
    cursor = conn.cursor()
    
    # Parking Slot Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS parking_slot (
        id INTEGER PRIMARY KEY,
        slot_number VARCHAR(20) UNIQUE NOT NULL,
        status VARCHAR(20) DEFAULT 'AVAILABLE',
        current_vehicle_number VARCHAR(20)
    )
    ''')
    print("Created parking_slot table")

    # Parking Session Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS parking_session (
        id INTEGER PRIMARY KEY,
        vehicle_number VARCHAR(20) NOT NULL,
        slot_id INTEGER NOT NULL,
        entry_time DATETIME DEFAULT CURRENT_TIMESTAMP,
        exit_time DATETIME,
        duration_minutes INTEGER,
        status VARCHAR(20) DEFAULT 'ACTIVE',
        FOREIGN KEY(slot_id) REFERENCES parking_slot(id)
    )
    ''')
    print("Created parking_session table")

    # Parking Bill Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS parking_bill (
        id INTEGER PRIMARY KEY,
        session_id INTEGER NOT NULL,
        amount FLOAT NOT NULL,
        status VARCHAR(20) DEFAULT 'CALCULATED',
        generated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(session_id) REFERENCES parking_session(id)
    )
    ''')
    print("Created parking_bill table")
    
    # Parking Event Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS parking_event (
        id INTEGER PRIMARY KEY,
        vehicle_number VARCHAR(20),
        event_type VARCHAR(20),
        decision VARCHAR(20),
        reason TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    print("Created parking_event table")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    migrate()
