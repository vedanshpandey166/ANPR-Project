@bp.route('/admin', methods=['GET'])
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return "Access Denied", 403
        
    users = User.query.all()
    vehicles = Vehicle.query.all()
    approvals = Approval.query.order_by(Approval.timestamp.desc()).all()
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(100).all()
    
    return render_template('dashboard/admin_index.html', users=users, vehicles=vehicles, approvals=approvals, logs=logs)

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
        # Also mark driver verified? Maybe not.
        flash(f'Vehicle {vehicle.number_plate} approved.', 'success')
        log_action = "Vehicle Approved"
    elif action == 'unblock': # Same as approve basically, or pending?
        vehicle.status = 'approved' 
        flash(f'Vehicle {vehicle.number_plate} unblocked.', 'success')
        log_action = "Vehicle Unblocked"
        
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
