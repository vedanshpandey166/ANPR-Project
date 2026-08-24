from flask import Flask
from datetime import datetime, timedelta
from config import Config
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'

# IST Temporal Sync Helper
def ist_format(dt, format_string='%d-%m-%Y %I:%M:%S %p'):
    if not dt:
        return "---"
    # Database stores UTC, convert to IST (+5:30)
    try:
        ist_dt = dt + timedelta(hours=5, minutes=30)
        return ist_dt.strftime(format_string)
    except (TypeError, AttributeError):
        # Graceful fallback if dt is not a datetime object
        return str(dt)

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Register blueprints
    from app.routes import auth, dashboard, api, anpr
    app.register_blueprint(auth.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(api.bp)
    app.register_blueprint(anpr.bp)

    # Global Template Environment
    app.jinja_env.filters['ist_format'] = ist_format
    app.jinja_env.globals.update(ist_format=ist_format)

    return app
