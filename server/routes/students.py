from flask import Blueprint, request, jsonify
from models import db
from models.student import Student
from utils.auth_utils import hash_password, require_teacher_auth
from utils.excel_parser import parse_students_excel

students_bp = Blueprint('students', __name__)


@students_bp.route('/api/students', methods=['GET'])
@require_teacher_auth
def list_students():
    q = request.args.get('q', '')
    query = Student.query
    if q:
        query = query.filter(
            (Student.student_no.ilike(f'%{q}%')) | (Student.name.ilike(f'%{q}%'))
        )
    students = query.order_by(Student.student_no).all()
    return jsonify({'code': 200, 'data': [s.to_dict() for s in students]})


@students_bp.route('/api/students', methods=['POST'])
@require_teacher_auth
def create_student():
    data = request.get_json()
    student_no = data.get('student_no', '').strip()
    if not student_no:
        return jsonify({'code': 400, 'message': 'Student ID required'}), 400
    if Student.query.filter_by(student_no=student_no).first():
        return jsonify({'code': 409, 'message': 'Student ID already exists'}), 409
    password = student_no[-5:]
    student = Student(
        student_no=student_no,
        name=data.get('name', '').strip(),
        password=hash_password(password),
        class_name=data.get('class_name', '').strip(),
    )
    db.session.add(student)
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Student created', 'data': student.to_dict()})


@students_bp.route('/api/students/<student_no>', methods=['DELETE'])
@require_teacher_auth
def delete_student(student_no):
    student = Student.query.filter_by(student_no=student_no).first_or_404()
    db.session.delete(student)
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Student deleted'})


@students_bp.route('/api/students/import', methods=['POST'])
@require_teacher_auth
def import_students():
    if 'file' not in request.files:
        return jsonify({'code': 400, 'message': 'No file uploaded'}), 400
    file = request.files['file']
    try:
        rows = parse_students_excel(file.stream)
    except Exception as e:
        return jsonify({'code': 400, 'message': f'Failed to parse file: {e}'}), 400

    created, updated, skipped = 0, 0, 0
    for row in rows:
        sno = row['student_no']
        existing = Student.query.filter_by(student_no=sno).first()
        if existing:
            existing.name = row['name'] or existing.name
            existing.class_name = row['class_name'] or existing.class_name
            updated += 1
        else:
            password = sno[-5:]
            student = Student(
                student_no=sno,
                name=row['name'],
                password=hash_password(password),
                class_name=row['class_name'],
            )
            db.session.add(student)
            created += 1
    db.session.commit()
    return jsonify({'code': 200, 'message': f'Import complete: {created} created, {updated} updated',
                    'data': {'created': created, 'updated': updated}})


@students_bp.route('/api/students/<student_no>/reset-password', methods=['POST'])
@require_teacher_auth
def reset_password(student_no):
    student = Student.query.filter_by(student_no=student_no).first_or_404()
    student.password = hash_password(student_no[-5:])
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Password reset to last 5 digits of student ID'})
