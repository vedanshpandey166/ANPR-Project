from flask import Blueprint, request, jsonify, url_for
from app.utils.ocr_groq import detect_number_plate_groq
from app.models import Vehicle, Approval, User
from flask_login import login_required, current_user
from app import db
from datetime import datetime

bp = Blueprint('api', __name__, url_prefix='/api')

@bp.route('/detect-plate', methods=['POST'])
@login_required 
def detect_plate():
    try:
        # Support both JSON and FormData
        if request.is_json:
            data = request.get_json(silent=True) or {}
            mode = data.get('mode', 'IMAGE')
            image_data = data.get('image')
            if mode == 'TEXT':
                image_data = data.get('text', '')
        else:
            mode = request.form.get('mode', 'IMAGE')
            if 'image' in request.files:
                image_data = request.files['image']
            else:
                image_data = request.form.get('image') or request.form.get('text', '')
        
        if not image_data:
            return jsonify({"error": "No input provided"}), 400

        print(f"ANPR Request received. Mode: {mode}")
        result = detect_number_plate_groq(image_data, mode)
        
        # Priority 1: Clear API Errors (Groq Connection, Keys, etc.)
        if "error" in result and not result.get('is_valid'):
            # If the error is a format mismatch, give 400. If it's a system crash, give 500.
            status = 400 if "not matched" in result.get('error', '').lower() else 500
            return jsonify({
                "error": result.get('error'),
                "is_valid": False,
                "raw_text": result.get('raw_text', 'SCAN_FAILED')
            }), status
            
        return jsonify(result)
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"ANPR Error Traceback:\n{error_trace}")
        return jsonify({"error": f"System error: {str(e)}"}), 500

@bp.route('/check-plate', methods=['POST'])
@login_required
def check_plate():
    # Called when user confirms a plate
    data = request.json or {}
    plate = data.get('plate')
    
    if not plate:
         return jsonify({"error": "No plate provided"}), 400
         
    vehicle = Vehicle.query.filter_by(number_plate=plate).first()
    
    if vehicle:
        # Vehicle exists -> Redirect to Vehicle Details (for now dashboard with filter?)
        # Or better, return info so frontend can redirect or show modal
        return jsonify({
            "exists": True,
            "redirect_url": url_for('dashboard.view_vehicle', plate=plate),
            "vehicle": {
                "driver_name": vehicle.driver_name,
                "status": vehicle.status
            }
        })
    else:
        # Vehicle does not exist -> Redirect to Registration
        # We can pre-fill the registration form via query params
        return jsonify({
            "exists": False,
            "redirect_url": url_for('dashboard.add_vehicle', plate=plate)
        })
