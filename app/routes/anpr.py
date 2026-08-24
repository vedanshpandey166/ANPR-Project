from flask import Blueprint, render_template
from flask_login import login_required

bp = Blueprint('anpr', __name__, url_prefix='/anpr')

@bp.route('/detect')
@login_required
def detect():
    return render_template('anpr/detect.html')
