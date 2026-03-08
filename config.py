import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'phishsim-dev-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f'sqlite:///{os.path.join(BASE_DIR, "phishsim.db")}')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Server settings
    SERVER_HOST = os.environ.get('SERVER_HOST', '127.0.0.1')
    SERVER_PORT = int(os.environ.get('SERVER_PORT', 5000))
    BASE_URL = os.environ.get('BASE_URL', f'http://{SERVER_HOST}:{SERVER_PORT}')
