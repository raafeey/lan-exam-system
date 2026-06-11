import jwt
import bcrypt
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import request, jsonify, current_app


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def check_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def generate_token(payload: dict, expires_minutes: int = 120) -> str:
    payload = payload.copy()
    payload['exp'] = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    return jwt.encode(payload, current_app.config['JWT_SECRET'], algorithm='HS256')


def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, current_app.config['JWT_SECRET'], algorithms=['HS256'])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def _get_bearer_token():
    auth = request.headers.get('Authorization', '')
    if auth.startswith('Bearer '):
        return auth[7:]
    return None


def require_teacher_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _get_bearer_token()
        if not token:
            return jsonify({'code': 401, 'message': 'Authentication required'}), 401
        payload = decode_token(token)
        if not payload or payload.get('type') != 'teacher':
            return jsonify({'code': 401, 'message': 'Invalid or expired token'}), 401
        request.teacher_id = payload.get('teacher_id')
        request.teacher_role = payload.get('role', 'teacher')
        request.teacher_username = payload.get('username')
        return f(*args, **kwargs)
    return decorated


def require_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _get_bearer_token()
        if not token:
            return jsonify({'code': 401, 'message': 'Authentication required'}), 401
        payload = decode_token(token)
        if not payload or payload.get('type') != 'teacher':
            return jsonify({'code': 401, 'message': 'Invalid or expired token'}), 401
        if payload.get('role') != 'admin':
            return jsonify({'code': 403, 'message': 'Admin access required'}), 403
        request.teacher_id = payload.get('teacher_id')
        request.teacher_role = payload.get('role', 'teacher')
        return f(*args, **kwargs)
    return decorated


def require_student_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _get_bearer_token()
        if not token:
            return jsonify({'code': 401, 'message': 'Authentication required'}), 401
        payload = decode_token(token)
        if not payload or payload.get('type') != 'student':
            return jsonify({'code': 401, 'message': 'Invalid or expired token'}), 401
        request.student_no = payload.get('student_no')
        request.exam_record_id = payload.get('exam_record_id')
        return f(*args, **kwargs)
    return decorated
