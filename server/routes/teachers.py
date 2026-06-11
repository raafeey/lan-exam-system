from flask import Blueprint, request, jsonify
from models import db
from models.teacher import Teacher
from utils.auth_utils import hash_password, require_teacher_auth, require_admin

teachers_bp = Blueprint('teachers', __name__)


@teachers_bp.route('/api/teachers', methods=['GET'])
@require_admin
def list_teachers():
    teachers = Teacher.query.order_by(Teacher.created_at).all()
    return jsonify({'code': 200, 'data': [t.to_dict() for t in teachers]})


@teachers_bp.route('/api/teachers', methods=['POST'])
@require_admin
def create_teacher():
    data = request.get_json()
    username = data.get('username', '').strip()
    if not username:
        return jsonify({'code': 400, 'message': 'Username required'}), 400
    if Teacher.query.filter_by(username=username).first():
        return jsonify({'code': 409, 'message': 'Username already exists'}), 409
    teacher = Teacher(
        username=username,
        name=data.get('name', username),
        password=hash_password(data.get('password', 'teacher123')),
        role=data.get('role', 'teacher'),
    )
    db.session.add(teacher)
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Teacher created', 'data': teacher.to_dict()})


@teachers_bp.route('/api/teachers/<int:teacher_id>', methods=['PUT'])
@require_admin
def update_teacher(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    data = request.get_json()
    if 'name' in data:
        teacher.name = data['name']
    if 'role' in data:
        teacher.role = data['role']
    if 'password' in data and data['password']:
        teacher.password = hash_password(data['password'])
    db.session.commit()
    return jsonify({'code': 200, 'data': teacher.to_dict()})


@teachers_bp.route('/api/teachers/<int:teacher_id>', methods=['DELETE'])
@require_admin
def delete_teacher(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    if teacher.role == 'admin' and Teacher.query.filter_by(role='admin').count() <= 1:
        return jsonify({'code': 400, 'message': 'Cannot delete the last admin'}), 400
    db.session.delete(teacher)
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Teacher deleted'})


@teachers_bp.route('/api/teacher/me', methods=['GET'])
@require_teacher_auth
def get_me():
    teacher = Teacher.query.get(request.teacher_id)
    return jsonify({'code': 200, 'data': teacher.to_dict()})


@teachers_bp.route('/api/teacher/change-password', methods=['POST'])
@require_teacher_auth
def change_password():
    data = request.get_json()
    teacher = Teacher.query.get(request.teacher_id)
    from utils.auth_utils import check_password
    if not check_password(data.get('old_password', ''), teacher.password):
        return jsonify({'code': 400, 'message': 'Incorrect current password'}), 400
    teacher.password = hash_password(data.get('new_password', ''))
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Password changed successfully'})
