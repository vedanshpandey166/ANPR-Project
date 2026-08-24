from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='user') # 'admin' or 'user'
    is_verified = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='active') # 'active', 'blocked'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    audit_logs = db.relationship('AuditLog', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number_plate = db.Column(db.String(20), unique=True, nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True) # Could be registered by admin for a user, or self-registered
    
    driver_name = db.Column(db.String(100), nullable=False)
    driver_phone = db.Column(db.String(20), nullable=False)
    # New Registration Fields
    vehicle_type = db.Column(db.String(50))
    brand_model = db.Column(db.String(100))
    color = db.Column(db.String(50))
    id_type = db.Column(db.String(50))
    id_reference = db.Column(db.String(50)) # masked ID
    
    status = db.Column(db.String(20), default='approved') # default to approved for this flow
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    driver_email = db.Column(db.String(120), nullable=True) # Changed to nullable
    driver_email_verified = db.Column(db.Boolean, default=True) # Default True for local entry

    # Relationships
    owner = db.relationship('User', backref='vehicles', lazy=True)
    approvals = db.relationship('Approval', backref='vehicle', lazy=True)

    @property
    def owner_name(self):
        if self.owner:
            return self.owner.name
        return "System"

class Approval(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.id'), nullable=False)
    requester_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False) # User requesting entry (e.g. guard or the user themselves)
    approver_email = db.Column(db.String(120), nullable=False) # Driver email
    status = db.Column(db.String(20), default='pending') # pending, approved, denied, expired
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # New Fields for Time-Bound Flow
    expiry_timestamp = db.Column(db.DateTime)
    response_timestamp = db.Column(db.DateTime)
    token = db.Column(db.String(100), unique=True) # Secure token for the link

class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True) # Actor ID
    
    # Enhanced Fields
    actor_type = db.Column(db.String(20)) # ADMIN, USER, SYSTEM
    action = db.Column(db.String(255), nullable=False) # action_type
    target_entity = db.Column(db.String(50)) # USER, VEHICLE, APPROVAL
    target_id = db.Column(db.String(50)) # Identifier (ID or Plate)
    details = db.Column(db.Text) # JSON metadata or text description
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class ParkingSlot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slot_number = db.Column(db.String(20), unique=True, nullable=False)
    status = db.Column(db.String(20), default='AVAILABLE') # AVAILABLE, OCCUPIED
    current_vehicle_number = db.Column(db.String(20), nullable=True)

class ParkingSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(20), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey('parking_slot.id'), nullable=False)
    entry_time = db.Column(db.DateTime, default=datetime.utcnow)
    exit_time = db.Column(db.DateTime)
    duration_minutes = db.Column(db.Integer)
    status = db.Column(db.String(20), default='ACTIVE') # ACTIVE, COMPLETED
    
    slot = db.relationship('ParkingSlot', backref='sessions')

class ParkingBill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('parking_session.id'), unique=True, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='CALCULATED') # CALCULATED, PAID
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    session = db.relationship('ParkingSession', backref=db.backref('bill', uselist=False, cascade="all, delete-orphan"))

class ParkingEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(20))
    event_type = db.Column(db.String(20)) # ENTRY, EXIT
    decision = db.Column(db.String(20)) # ALLOWED, DENIED
    reason = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))
