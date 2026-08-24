from app import create_app, db
from app.models import ParkingSlot

app = create_app()

with app.app_context():
    count = 0
    for i in range(1, 16):
        slot_name = f"SLOT-{i}"
        slot = ParkingSlot.query.filter_by(slot_number=slot_name).first()
        if not slot:
            new_slot = ParkingSlot(slot_number=slot_name, status='AVAILABLE')
            db.session.add(new_slot)
            count += 1
    
    db.session.commit()
    print(f"Initialized {count} new parking slots. Total slots: 15.")
