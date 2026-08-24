import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'instance', 'anpr.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # API Keys
    GROQ_API_KEY = os.environ.get('GROQ_API_KEY')
    SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
    SENDGRID_FROM_EMAIL = os.environ.get('SENDGRID_FROM_EMAIL') 
    
    # Base URL for public links (email verification, etc.)
    BASE_URL = os.environ.get('BASE_URL') or 'http://127.0.0.1:5000' 

    # Increase upload limit for high-res images (32MB)
    MAX_CONTENT_LENGTH = 32 * 1024 * 1024
