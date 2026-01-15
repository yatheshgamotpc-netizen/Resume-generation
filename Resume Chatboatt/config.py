import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-very-secure'
    # Default to SQLite for ease of local testing if MySQL is not set up
    # To use MySQL: 'mysql+mysqlconnector://user:password@localhost/resume_chatbot_db'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///resume_chatbot.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = 'static/images'
