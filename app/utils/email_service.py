import os
from mailjet_rest import Client
from flask import current_app

def send_email(to_email, subject, html_content):
    api_key = os.environ.get('MAILJET_API_KEY')
    api_secret = os.environ.get('MAILJET_API_SECRET')
    from_email = os.environ.get('MAILJET_FROM_EMAIL')
    
    if not api_key or not api_secret:
        print("Mailjet API Key or Secret not configured.")
        return False
        
    mailjet = Client(auth=(api_key, api_secret), version='v3.1')
    
    data = {
      'Messages': [
        {
          'From': {
            'Email': from_email,
            'Name': "ANPR System"
          },
          'To': [
            {
              'Email': to_email,
              'Name': to_email.split('@')[0]
            }
          ],
          'Subject': subject,
          'HTMLPart': html_content
        }
      ]
    }
    
    try:
        result = mailjet.send.create(data=data)
        if result.status_code == 200:
            print(f"Email sent to {to_email} successfully.")
            return True
        else:
            print(f"Failed to send email. Status: {result.status_code}, Info: {result.json()}")
            return False
    except Exception as e:
        print(f"Error sending email to {to_email}: {e}")
        return False

def send_verification_email(user_email, token, password=None):
    base_url = current_app.config['BASE_URL']
    verification_link = f"{base_url}/verify/{token}"
    subject = "Verify your account - ANPR System"
    html_content = f"""
    <h3>Welcome to the ANPR System</h3>
    <p>Please click the link below to verify your email address:</p>
    <a href="{verification_link}">Verify Email</a>
    """
    
    if password:
        html_content += f"""
        <hr>
        <p><strong>Your Auto-Generated Password:</strong> {password}</p>
        <p>Please keep this password safe. You will need it to login after verification.</p>
        """
    
    html_content += "<p>If you did not register, please ignore this email.</p>"
    return send_email(user_email, subject, html_content)

def send_driver_verification_email(driver_email, vehicle_number, token):
    base_url = current_app.config['BASE_URL']
    verification_link = f"{base_url}/verify_driver/{token}"
    subject = f"Verify Owner Email for Vehicle {vehicle_number}"
    html_content = f"""
    <h3>Vehicle Registration Verification</h3>
    <p>You have been listed as the owner for vehicle <strong>{vehicle_number}</strong>.</p>
    <p>Please verify your email address to enable entry permissions for this vehicle.</p>
    <a href="{verification_link}">Verify Owner Email</a>
    """
    return send_email(driver_email, subject, html_content)

def send_approval_request(driver_email, vehicle_details, approval_token, expiry_minutes=10):
    base_url = current_app.config['BASE_URL']
    approve_link = f"{base_url}/process_approval/{approval_token}/yes"
    deny_link = f"{base_url}/process_approval/{approval_token}/no"
    
    subject = f"ACTION REQUIRED: Entry Request for {vehicle_details['number_plate']}"
    html_content = f"""
    <div style="font-family: Arial, sans-serif; padding: 20px; border: 1px solid #ccc;">
        <h2 style="color: #333;">Vehicle Entry Request</h2>
        <p><strong>Vehicle:</strong> {vehicle_details['number_plate']}</p>
        <p><strong>Location:</strong> Main Gate Parking</p>
        <p><strong>Time:</strong> {vehicle_details['timestamp']}</p>
        
        <p style="margin: 20px 0;">Do you visualize and authorize this vehicle to enter?</p>
        
        <div style="margin: 30px 0;">
            <a href="{approve_link}" style="background-color: #28a745; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold; margin-right: 10px;">✅ YES - Allow Entry</a>
            
            <a href="{deny_link}" style="background-color: #dc3545; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">❌ NO - Deny Entry</a>
        </div>
        
        <p style="color: #888; font-size: 0.9em;">
            This request will expire in <strong>{expiry_minutes} minutes</strong>.
            If you do not respond, entry will be automatically denied.
        </p>
    </div>
    """
    return send_email(driver_email, subject, html_content)

def send_admin_notification(event_type, details):
    from app.models import User
    try:
        admins = User.query.filter_by(role='admin').all()
        admin_emails = [admin.email for admin in admins]
        
        # Fallback to FROM_EMAIL if no admins found
        if not admin_emails:
            admin_emails = [os.environ.get('MAILJET_FROM_EMAIL')]
            
        subject = f"Admin Alert: {event_type}"
        html_content = f"<div style='font-family: Arial; padding: 15px; border: 1px solid #eee;'><h3>Admin Notification</h3><p><strong>Event:</strong> {event_type}</p><p>{details}</p><hr><small>This is an automated system alert.</small></div>"
        
        for email in admin_emails:
            send_email(email, subject, html_content)
    except Exception as e:
        print(f"Error sending admin notifications: {e}")
