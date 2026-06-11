import os
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_hex(32))
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'exam.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET = os.environ.get('JWT_SECRET', 'lan-exam-jwt-secret-2024')
    JWT_ALGORITHM = 'HS256'
    CORS_ORIGINS = ['http://localhost:3000', 'http://localhost:3001', 'http://127.0.0.1:3000', 'http://127.0.0.1:3001']
    DEFAULT_EXAM_DURATION = 90
    DEFAULT_LOGIN_DEADLINE = 10
    ADMIN_USERNAME = 'admin'
    ADMIN_PASSWORD = 'admin123'
