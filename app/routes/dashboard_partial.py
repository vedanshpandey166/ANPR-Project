@bp.route('/vehicles/add', methods=['GET', 'POST'])
@login_required
def add_vehicle():
    # Pre-fill plate from query param if available
    prefill_plate = request.args.get('plate', '')
    
    if request.method == 'POST':
        number_plate = request.form.get('number_plate')
        driver_email = request.form.get('driver_email')
        
        if Vehicle.query.filter_by(number_plate=number_plate).first():
            flash('Vehicle already registered.')
            return redirect(url_for('dashboard.add_vehicle', plate=number_plate))

        vehicle = Vehicle(
            number_plate=number_plate,
            driver_name=request.form.get('driver_name'),
            driver_phone=request.form.get('driver_phone'),
            driver_email=driver_email,
            fuel_type=request.form.get('fuel_type'),
            engine_capacity=request.form.get('engine_capacity'),
            owner_id=current_user.id,
            status='pending',
            driver_email_verified=False
        )
        
        db.session.add(vehicle)
        db.session.commit()
        
        token = generate_driver_token(driver_email, number_plate)
        send_driver_verification_email(driver_email, number_plate, token)
        
        log = AuditLog(user_id=current_user.id, action="Register Vehicle", details=f"Plate: {number_plate}, Driver: {driver_email}")
        db.session.add(log)
        db.session.commit()
        
        flash('Vehicle registered. Verification email sent to driver.', 'info')
        return redirect(url_for('dashboard.index'))
        
    return render_template('vehicles/add.html', prefill_plate=prefill_plate)
