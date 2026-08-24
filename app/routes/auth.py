from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, AuditLog
from app.utils.email_service import send_verification_email, send_admin_notification
from urllib.parse import urlparse
from itsdangerous import URLSafeTimedSerializer
from flask import current_app
import secrets
import string

bp = Blueprint('auth', __name__)

def generate_confirmation_token(email):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return serializer.dumps(email, salt='email-confirm-salt')

@bp.before_app_request
def enforce_verification():
    # List of endpoints that are allowed even if NOT verified
    allowed_endpoints = [
        'auth.login', 
        'auth.register', 
        'auth.logout', 
        'auth.verify_email',
        'static'
    ]
    
    if current_user.is_authenticated:
        if request.endpoint and request.endpoint not in allowed_endpoints:
            if not current_user.is_verified:
                flash('Please verify your email address to continue.', 'warning')
                return redirect(url_for('auth.login')) # Or a dedicated verify_notice page
            
            if current_user.status == 'blocked':
                logout_user()
                flash('Your account has been blocked.', 'danger')
                return redirect(url_for('auth.login'))

def confirm_token(token, expiration=3600):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        email = serializer.loads(
            token,
            salt='email-confirm-salt',
            max_age=expiration
        )
    except:
        return False
    return email

def generate_random_password(length=12):
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(secrets.choice(alphabet) for i in range(length))

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')

        if User.query.filter_by(email=email).first():
            flash('Email already registered.')
            return redirect(url_for('auth.register'))

        # Auto-generate password
        password = generate_random_password()
        
        user = User(name=name, email=email, phone=phone)
        user.set_password(password)
        
        # Check if this is the first user (make admin)
        if User.query.count() == 0:
            user.role = 'admin'
        
        db.session.add(user)
        db.session.commit()

        # Audit Log
        log = AuditLog(
            user_id=None,
            actor_type='SYSTEM',
            action='User Registration',
            target_entity='USER',
            target_id=str(user.id),
            details=f"New user {name} ({email}) registered."
        )
        db.session.add(log)
        db.session.commit()

        token = generate_confirmation_token(user.email)
        # Send password in email
        send_verification_email(user.email, token, password)
        
        # Notify Admin
        send_admin_notification("New User Registration", f"User {name} ({email}) has registered.")

        flash('A confirmation email with your password has been sent.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user is None or not user.check_password(password):
            flash('Invalid email or password')
            return redirect(url_for('auth.login'))
        
        if not user.is_verified:
            flash('Account not active. Please click the "Verify Email" link sent to your inbox.', 'warning')
            return redirect(url_for('auth.login'))
            
        if user.status == 'blocked':
            flash('Your account is blocked. Contact admin.', 'danger')
            return redirect(url_for('auth.login'))

        login_user(user)
        
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            next_page = url_for('dashboard.index')
        return redirect(next_page)
    
    return render_template('auth/login.html')

@bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@bp.route('/verify/<token>')
def verify_email(token):
    try:
        email = confirm_token(token)
    except:
        flash('The confirmation link is invalid or has expired.', 'danger')
        return redirect(url_for('auth.login'))
    
    user = User.query.filter_by(email=email).first_or_404()
    if user.is_verified:
        flash('Account already verified. Please login.', 'success')
    else:
        user.is_verified = True
        db.session.commit()
        send_admin_notification("User Verified", f"User {user.name} ({user.email}) has verified their email.")
        flash('You have confirmed your account. Please login with the password sent to your email.', 'success')
    
    return redirect(url_for('auth.login'))
