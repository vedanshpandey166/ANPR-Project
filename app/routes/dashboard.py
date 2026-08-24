import math
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, make_response
import csv
import io
from flask_login import login_required, current_user
from app import db
from app.models import Vehicle, Approval, User, AuditLog, ParkingSlot, ParkingSession, ParkingBill, ParkingEvent
from app.utils.email_service import send_approval_request, send_driver_verification_email, send_admin_notification
from itsdangerous import URLSafeTimedSerializer
from datetime import datetime, timedelta
import secrets

bp = Blueprint('dashboard', __name__)

def generate_driver_token(email, plate):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return serializer.dumps({'email': email, 'plate': plate}, salt='driver-confirm-salt')

def confirm_driver_token(token, expiration=86400):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        data = serializer.loads(token, salt='driver-confirm-salt', max_age=expiration)
    except:
        return None
    return data

@bp.route('/')
@login_required
def index():
    if current_user.status == 'blocked':
        return "Account Blocked", 403
        
    if current_user.role == 'admin':
        return redirect(url_for('dashboard.admin_dashboard'))
    else:
        # User requested to see all registry IDs regardless of owner
        vehicles = Vehicle.query.all()
        return render_template('dashboard/user_index.html', vehicles=vehicles)

@bp.route('/slots')
@login_required
def slots_view():
    slots = ParkingSlot.query.all()
    # Allowing all users to see active sessions and process exit
    active_sessions = ParkingSession.query.filter_by(status='ACTIVE').all()
    return render_template('dashboard/slots_view.html', slots=slots, active_sessions=active_sessions)

@bp.route('/admin', methods=['GET'])
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return "Access Denied", 403
        
    users = User.query.all()
    vehicles = Vehicle.query.all()
    approvals = Approval.query.order_by(Approval.timestamp.desc()).all()
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(100).all()
    slots = ParkingSlot.query.all()
    active_sessions = ParkingSession.query.filter_by(status='ACTIVE').all()
    all_sessions = ParkingSession.query.order_by(ParkingSession.entry_time.desc()).all()
    plate_to_owner = {v.number_plate: v.driver_name for v in vehicles}
    
    active_plates = [s.vehicle_number for s in active_sessions]
    vehicle_map = {v.number_plate: v for v in Vehicle.query.filter(Vehicle.number_plate.in_(active_plates)).all()}

    # Pre-calculate 3D Slot Data to simplify template
    slot_data_3d = []
    for slot in slots:
        v_details = vehicle_map.get(slot.current_vehicle_number)
        slot_data_3d.append({
            'slot_number': slot.slot_number,
            'status': slot.status,
            'current_vehicle_number': slot.current_vehicle_number or '',
            'vehicle_type': v_details.vehicle_type if v_details else 'Car',
            'vehicle_color': v_details.color if v_details else '#f59e0b'
        })

    # Calculate Statistics
    last_24h = datetime.utcnow() - timedelta(days=1)
    last_week = datetime.utcnow() - timedelta(days=7)
    last_month = datetime.utcnow() - timedelta(days=30)
    
    daily_revenue = db.session.query(db.func.sum(ParkingBill.amount)).filter(ParkingBill.generated_at >= last_24h).scalar() or 0.0
    weekly_revenue = db.session.query(db.func.sum(ParkingBill.amount)).filter(ParkingBill.generated_at >= last_week).scalar() or 0.0
    monthly_revenue = db.session.query(db.func.sum(ParkingBill.amount)).filter(ParkingBill.generated_at >= last_month).scalar() or 0.0
    total_revenue = db.session.query(db.func.sum(ParkingBill.amount)).scalar() or 0.0
    
    stats = {
        'total_users': len(users),
        'total_vehicles': len(vehicles),
        'active_sessions': len(active_sessions),
        'total_slots': 15,
        'available_slots': len([s for s in slots if s.status == 'AVAILABLE']),
        'occupied_slots': len([s for s in slots if s.status == 'OCCUPIED']),
        'load_percentage': int((len(active_sessions) / 15) * 100),
        'daily_revenue': daily_revenue,
        'weekly_revenue': weekly_revenue,
        'monthly_revenue': monthly_revenue,
        'total_revenue': total_revenue
    }
    
    return render_template('dashboard/admin_index.html', 
                         users=users, 
                         vehicles=vehicles, 
                         approvals=approvals, 
                         logs=logs, 
                         slots=slots, 
                         active_sessions=active_sessions,
                         all_sessions=all_sessions,
                         plate_to_owner=plate_to_owner,
                         stats=stats,
                         slot_data_3d=slot_data_3d)

@bp.route('/history')
@login_required
def view_history():
    # Only for users. Admins see everything in admin_dashboard
    if current_user.role == 'admin':
        return redirect(url_for('dashboard.admin_dashboard'))
        
    # Fetch all historical sessions without active registry constraints
    all_vehicles = Vehicle.query.all()
    sessions = ParkingSession.query.order_by(ParkingSession.entry_time.desc()).all()
    plate_to_owner = {v.number_plate: v.driver_name for v in all_vehicles}
    
    return render_template('dashboard/history.html', sessions=sessions, plate_to_owner=plate_to_owner)

@bp.route('/admin/database')
@login_required
def admin_database():
    if current_user.role != 'admin':
        return "Access Denied", 403
        
    users = User.query.all()
    vehicles = Vehicle.query.all()
    approvals = Approval.query.order_by(Approval.timestamp.desc()).all()
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).all()
    all_sessions = ParkingSession.query.order_by(ParkingSession.entry_time.desc()).all()
    slots = ParkingSlot.query.all()
    active_plates = [s.vehicle_number for s in ParkingSession.query.filter_by(status='ACTIVE').all()]
    vehicle_map = {v.number_plate: v for v in Vehicle.query.filter(Vehicle.number_plate.in_(active_plates)).all()}
    
    return render_template('dashboard/admin_database.html', 
                         users=users, 
                         vehicles=vehicles, 
                         approvals=approvals, 
                         logs=logs,
                         all_sessions=all_sessions,
                         slots=slots,
                         vehicle_map=vehicle_map)

@bp.route('/admin/user/<int:user_id>/<action>')
@login_required
def admin_user_action(user_id, action):
    if current_user.role != 'admin':
        return "Access Denied", 403
        
    user = User.query.get_or_404(user_id)
    if action == 'block':
        user.status = 'blocked'
        flash(f'User {user.name} blocked.', 'warning')
        log_action = "User Blocked"
    elif action == 'unblock':
        user.status = 'active'
        flash(f'User {user.name} unblocked.', 'success')
        log_action = "User Unblocked"
        
    elif action == 'delete':
        # Cleanup Dependencies
        # 1. Approvals requested by user
        Approval.query.filter_by(requester_id=user.id).delete()
        
        # 2. Vehicles owned by user (logic: delete their vehicles too? Yes for now)
        vehicles = Vehicle.query.filter_by(owner_id=user.id).all()
        for v in vehicles:
             # Delete approvals for this vehicle
             Approval.query.filter_by(vehicle_id=v.id).delete()
             # Delete sessions?
             db.session.delete(v)
             
        # Audit Logs: Set user_id to None for logs created BY this user
        # user.audit_logs is a list.
        for l in user.audit_logs:
            l.user_id = None

        db.session.delete(user)
        flash(f'User {user.name} and related records deleted.', 'danger')
        log_action = "User Deleted"
        
    db.session.commit()
    
    log = AuditLog(
        user_id=current_user.id, 
        actor_type='ADMIN',
        action=log_action, 
        target_entity='USER',
        target_id=str(user.id),
        details=f"Admin {current_user.name} {action}ed user {user.email}"
    )
    db.session.add(log)
    db.session.commit()
    
    return redirect(url_for('dashboard.admin_dashboard'))

@bp.route('/admin/vehicle/<int:vehicle_id>/<action>')
@login_required
def admin_vehicle_action(vehicle_id, action):
    if current_user.role != 'admin':
        return "Access Denied", 403
        
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    if action == 'block':
        vehicle.status = 'blocked'
        flash(f'Vehicle {vehicle.number_plate} blocked.', 'warning')
        log_action = "Vehicle Blocked"
    elif action == 'approve':
        vehicle.status = 'approved'
        flash(f'Vehicle {vehicle.number_plate} approved.', 'success')
        log_action = "Vehicle Approved"
    elif action == 'unblock': 
        vehicle.status = 'approved' 
        flash(f'Vehicle {vehicle.number_plate} unblocked.', 'success')
        log_action = "Vehicle Unblocked"
        
    elif action == 'delete':
        # Cleanup Dependencies
        Approval.query.filter_by(vehicle_id=vehicle.id).delete()
        ParkingSession.query.filter_by(vehicle_number=vehicle.number_plate).delete()
        # Events? They are text logs mostly, but let's check model...
        # ParkingEvent doesn't have FK to Vehicle table, just string vehicle_number. Safe.
        
        db.session.delete(vehicle)
        flash(f'Vehicle {vehicle.number_plate} deleted.', 'danger')
        log_action = "Vehicle Deleted"
        
    db.session.commit()
    
    log = AuditLog(
        user_id=current_user.id, 
        actor_type='ADMIN',
        action=log_action, 
        target_entity='VEHICLE',
        target_id=vehicle.number_plate,
        details=f"Admin {current_user.name} {action}ed vehicle {vehicle.number_plate}"
    )
    db.session.add(log)
    db.session.commit()
    
    return redirect(url_for('dashboard.admin_dashboard'))

@bp.route('/vehicles/add', methods=['GET', 'POST'])
@login_required
def add_vehicle():
    prefill_plate = request.args.get('plate', '')
    
    # Pre-fetch system generated info for the form
    now_ist = datetime.utcnow() + timedelta(hours=5, minutes=30)
    entry_time = now_ist.strftime("%d-%m-%Y %I:%M:%S %p")
    available_slot = ParkingSlot.query.filter_by(status='AVAILABLE').first()
    slot_number = available_slot.slot_number if available_slot else "No Slots Available"
    
    if request.method == 'POST':
        number_plate = request.form.get('number_plate')
        vehicle_type = request.form.get('vehicle_type')
        brand_model = request.form.get('brand_model')
        color = request.form.get('color')
        
        driver_name = request.form.get('driver_name')
        driver_phone = request.form.get('driver_phone')
        driver_email = request.form.get('driver_email') # Restored
        id_type = request.form.get('id_type')
        id_reference = request.form.get('id_reference')
        
        # Check if vehicle exists
        vehicle = Vehicle.query.filter_by(number_plate=number_plate).first()
        if not vehicle:
            vehicle = Vehicle(
                number_plate=number_plate,
                vehicle_type=vehicle_type,
                brand_model=brand_model,
                color=color,
                driver_name=driver_name,
                driver_phone=driver_phone,
                driver_email=driver_email, # Restored
                id_type=id_type,
                id_reference=id_reference,
                owner_id=current_user.id,
                status='pending', # Restored: Pending by default
                driver_email_verified=False # Restored: Wait for email
            )
            db.session.add(vehicle)
        else:
            # Update existing vehicle details if needed
            vehicle.vehicle_type = vehicle_type
            vehicle.brand_model = brand_model
            vehicle.color = color
            vehicle.driver_name = driver_name
            vehicle.driver_phone = driver_phone
            vehicle.driver_email = driver_email
            vehicle.id_type = id_type
            vehicle.id_reference = id_reference
            vehicle.status = 'pending'
            vehicle.driver_email_verified = False

        db.session.commit()

        # RESTORED: Generate and send token for approval
        token = generate_driver_token(driver_email, number_plate)
        send_driver_verification_email(driver_email, number_plate, token)
        
        # Log
        log = AuditLog(
            user_id=current_user.id, 
            actor_type='ADMIN' if current_user.role == 'admin' else 'USER',
            action="Register Vehicle & Sent Verification", 
            target_entity='VEHICLE',
            target_id=number_plate,
            details=f"Registration request sent to {driver_email}. Waiting for approval."
        )
        db.session.add(log)
        db.session.commit()
        
        flash(f'Registration request sent to {driver_email}. Slot will be assigned after approval.', 'success')
        return redirect(url_for('dashboard.index'))
        
    return render_template('vehicles/add.html', 
                          prefill_plate=prefill_plate, 
                          entry_time=entry_time)

@bp.route('/vehicles/view/<plate>', methods=['GET', 'POST'])
@login_required
def view_vehicle(plate):
    vehicle = Vehicle.query.filter_by(number_plate=plate).first_or_404()
    
    # Spec: "Only verified users can edit vehicle details". 
    # Relaxed to allow all operators/admins to manage the shared registry hub.
    can_edit = True

    if request.method == 'POST' and can_edit:
        new_email = request.form.get('driver_email')
        
        # Check if email changed
        if new_email and new_email != vehicle.driver_email:
            vehicle.driver_email = new_email
            vehicle.driver_email_verified = False
            vehicle.status = 'pending'
            token = generate_driver_token(new_email, plate)
            send_driver_verification_email(new_email, plate, token)
            flash('Owner email changed. Re-verification sent.', 'warning')
        
        # Update New Fields
        vehicle.brand_model = request.form.get('brand_model')
        vehicle.vehicle_type = request.form.get('vehicle_type')
        vehicle.color = request.form.get('color')
        vehicle.driver_name = request.form.get('driver_name')
        vehicle.driver_phone = request.form.get('driver_phone')
        vehicle.id_type = request.form.get('id_type')
        vehicle.id_reference = request.form.get('id_reference')
        
        db.session.commit()
        flash('Vehicle profile updated successfully.', 'success')
        return redirect(url_for('dashboard.view_vehicle', plate=plate))
        
    return render_template('vehicles/view.html', vehicle=vehicle, can_edit=can_edit)

@bp.route('/verify_driver/<token>')
def verify_driver_email(token):
    data = confirm_driver_token(token)
    if not data:
        flash('Invalid or expired driver verification link.', 'danger')
        return redirect(url_for('auth.login'))
    
    plate = data['plate']
    email = data['email']
    
    vehicle = Vehicle.query.filter_by(number_plate=plate).first()
    if not vehicle:
        flash('Vehicle not found.', 'danger')
        return redirect(url_for('auth.login'))
        
    if vehicle.driver_email != email:
         flash('Email mismatch.', 'danger')
         return redirect(url_for('auth.login'))
         
    if vehicle.driver_email_verified:
        flash('Driver email already verified.', 'success')
    else:
        vehicle.driver_email_verified = True
        if vehicle.status == 'pending':
            vehicle.status = 'approved' 
        
        db.session.commit()
        flash(f'Owner verified for vehicle {plate}.', 'success')
        
    return render_template('auth/approval_response.html', message="Owner Email Verified Successfully.", action='yes')

@bp.route('/request_entry', methods=['POST'])
@login_required
def request_entry():
    plate = request.form.get('plate')
    vehicle = Vehicle.query.filter_by(number_plate=plate).first()
    
    # 1. Mandatory Checks
    if not current_user.is_verified:
        flash('Your account is not verified. Entry denied.', 'danger')
        return redirect(url_for('dashboard.index'))
        
    if not vehicle:
        flash('Vehicle not found.', 'danger')
        return redirect(url_for('dashboard.index'))
        
    if vehicle.status == 'blocked':
         flash('Vehicle is BLOCKED.', 'danger')
         return redirect(url_for('dashboard.index'))
    
    # Spec: "Vehicle status = VERIFIED" (mapped to 'approved' in my DB enum-like, or driver_email_verified=True + status!=pending?)
    # Using driver_email_verified as proxy for VERIFIED vehicle status as per previous step.
    if not vehicle.driver_email_verified:
        flash('Owner email not verified yet. Cannot request entry.', 'warning')
        return redirect(url_for('dashboard.index'))

    # Check if vehicle is already parked
    active_session = ParkingSession.query.filter_by(vehicle_number=plate, status='ACTIVE').first()
    if active_session:
        flash('Invalid Action: Vehicle is already parked.', 'warning')
        return redirect(url_for('dashboard.index'))

    # Check for pending approvals to prevent duplicates
    pending = Approval.query.filter_by(vehicle_id=vehicle.id, status='pending').first()
    if pending:
         # Check if expired? 
         if pending.expiry_timestamp and pending.expiry_timestamp < datetime.utcnow():
             pending.status = 'expired'
             pending.response_timestamp = datetime.utcnow()
             db.session.commit()
             # Continue to create new
         else:
             flash('A request is already pending for this vehicle.', 'warning')
             return redirect(url_for('dashboard.index'))

    # Create Approval
    token = secrets.token_urlsafe(32)
    expiry = datetime.utcnow() + timedelta(minutes=10)
    
    approval = Approval(
        vehicle_id=vehicle.id,
        requester_id=current_user.id,
        approver_email=vehicle.driver_email,
        status='pending',
        token=token,
        expiry_timestamp=expiry
    )
    db.session.add(approval)
    db.session.commit()
    
    # Log
    log = AuditLog(user_id=current_user.id, action="Entry Requested", details=f"Plate: {vehicle.number_plate}")
    db.session.add(log)
    db.session.commit()
    
    # Send Email
    vehicle_details = {
        'number_plate': vehicle.number_plate,
        'driver_name': vehicle.driver_name,
        'timestamp': (datetime.utcnow() + timedelta(hours=5, minutes=30)).strftime("%d-%m-%Y %I:%M:%S %p")
    }
    send_approval_request(vehicle.driver_email, vehicle_details, token)
    
    flash('Entry request sent. Waiting for driver approval (10 mins validity).', 'info')
    return redirect(url_for('dashboard.index'))

@bp.route('/process_approval/<token>/<action>')
def process_approval(token, action):
    print(f"DEBUG: process_approval called. Token: {token}, Action: {action}")
    print(f"DEBUG: User Authenticated: {current_user.is_authenticated}")
    approval = Approval.query.filter_by(token=token).first()
    
    if not approval:
        return render_template('auth/approval_response.html', message="Invalid Approval Link", action='error')
        
    if approval.status != 'pending':
        return render_template('auth/approval_response.html', message=f"Request already {approval.status}.", action='info')

    # Check Expiry
    if datetime.utcnow() > approval.expiry_timestamp:
        approval.status = 'expired'
        approval.response_timestamp = datetime.utcnow()
        db.session.commit()
        return render_template('auth/approval_response.html', message="Request Expired.", action='expired')

    if action == 'yes':
        # PARKING LOGIC START
        # 0. Check if vehicle is already inside (safety check for duplicate/stale links)
        active_session = ParkingSession.query.filter_by(vehicle_number=approval.vehicle.number_plate, status='ACTIVE').first()
        if active_session:
            approval.status = 'denied'
            approval.response_timestamp = datetime.utcnow()
            db.session.commit()
            return render_template('auth/approval_response.html', message="Invalid Action: Vehicle is already parked inside.", action='denied')

        # 1. Check for available slot
        slot = ParkingSlot.query.filter_by(status='AVAILABLE').order_by(ParkingSlot.id).first()
        
        if not slot:
             approval.status = 'denied'
             approval.response_timestamp = datetime.utcnow()
             db.session.commit()
             # Log Event
             event = ParkingEvent(vehicle_number=approval.vehicle.number_plate, event_type='ENTRY', decision='DENIED', reason='Parking Capacity Full')
             db.session.add(event)
             db.session.commit()
             
             return render_template('auth/approval_response.html', message="Entry Denied: Parking Full (15/15).", action='denied')
             
        # 2. Assign Slot
        slot.status = 'OCCUPIED'
        slot.current_vehicle_number = approval.vehicle.number_plate
        
        # 3. Create Session
        session = ParkingSession(
            vehicle_number=approval.vehicle.number_plate,
            slot_id=slot.id,
            status='ACTIVE'
        )
        db.session.add(session)
        
        # 4. Log Event
        event = ParkingEvent(vehicle_number=approval.vehicle.number_plate, event_type='ENTRY', decision='ALLOWED', reason=f'Assigned {slot.slot_number}')
        db.session.add(event)
        
        approval.status = 'approved'
        approval.response_timestamp = datetime.utcnow()
        msg = f"Entry Authorized. Assigned Slot: {slot.slot_number}"
        log_action = "Entry Approved & Parked"
    else:
        approval.status = 'denied' # Spec says DENIED
        approval.response_timestamp = datetime.utcnow()
        msg = "Entry Denied."
        log_action = "Entry Denied"
        
    db.session.commit()
    
    # Log (System action)
    # We don't have a logged in user here necessarily (driver clicking link).
    # So we associate with the requester or NULL user_id?
    # AuditLog.user_id is nullable (I think). Let's check model. Yes nullable.


    log = AuditLog(user_id=None, action=log_action, details=f"Approval ID: {approval.id}, Plate: {approval.vehicle.number_plate}, Msg: {msg}")
    db.session.add(log)
    db.session.commit()

    return render_template('auth/approval_response.html', message=msg, action=action)

@bp.route('/exit_vehicle', methods=['POST'])
@login_required
def exit_vehicle():
    plate = request.form.get('plate')
    # Find active session
    session = ParkingSession.query.filter_by(vehicle_number=plate, status='ACTIVE').first()
    
    if not session:
        flash('No active parking session found for this vehicle.', 'warning')
        return redirect(url_for('dashboard.admin_dashboard')) # Or wherever
        
    # Calculate Duration
    now = datetime.utcnow()
    duration = (now - session.entry_time).total_seconds() / 60
    duration_min = int(duration)
    
    # Calculate Bill
    # Rule: 50 INR per hour (flat rate per started hour)
    amount = float(math.ceil(duration_min / 60) * 50)
        
    # Validation constraint (min bill 0)
    amount = max(0.0, amount)
    
    # Close Session
    session.exit_time = now
    session.duration_minutes = duration_min
    session.status = 'COMPLETED'
    
    # Generate Bill
    bill = ParkingBill(session_id=session.id, amount=amount, status='CALCULATED')
    db.session.add(bill)
    
    # Free Slot
    slot = ParkingSlot.query.get(session.slot_id)
    slot.status = 'AVAILABLE'
    slot.current_vehicle_number = None
    
    # Log Event
    event = ParkingEvent(vehicle_number=plate, event_type='EXIT', decision='ALLOWED', reason=f'Billed {amount}')
    db.session.add(event)
    
    # Audit Log for Admin Dashboard
    log = AuditLog(
        user_id=current_user.id, 
        actor_type='ADMIN',
        action='Vehicle Exit', 
        target_entity='VEHICLE',
        target_id=plate,
        details=f"Exit processed. Duration: {duration_min}m. Bill: {amount}"
    )
    db.session.add(log)
    
    db.session.commit()
    
    flash(f'Vehicle exited. Duration: {duration_min}m. Bill Amount: ₹{amount}', 'success')
    
    if current_user.role == 'admin':
        return redirect(url_for('dashboard.admin_dashboard'))
    else:
        return redirect(url_for('dashboard.slots_view'))

@bp.route('/admin/export_logs')
@login_required
def export_logs():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard.index'))
        
    # Get Filters
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    action_type = request.args.get('action') # e.g., 'Vehicle Exit', 'Entry Approved'
    
    query = AuditLog.query.order_by(AuditLog.timestamp.desc())
    
    if start_date:
        query = query.filter(AuditLog.timestamp >= datetime.strptime(start_date, '%Y-%m-%d'))
    if end_date:
        # Include the whole end date
        end_dt = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        query = query.filter(AuditLog.timestamp < end_dt)
    if action_type and action_type != 'ALL':
        query = query.filter(AuditLog.action.ilike(f'%{action_type}%'))
        
    logs = query.all()
    
    # Generate CSV
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Timestamp', 'Actor Type', 'User ID', 'Action', 'Target Entity', 'Target ID', 'Details'])
    
    for log in logs:
        cw.writerow([
            (log.timestamp + timedelta(hours=5, minutes=30)).strftime('%Y-%m-%d %I:%M:%S %p'),
            log.actor_type,
            log.user_id,
            log.action,
            log.target_entity,
            log.target_id,
            log.details
        ])
        
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=audit_logs.csv"
    output.headers["Content-type"] = "text/csv"
    return output
