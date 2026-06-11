from flask import Blueprint, request, jsonify, current_app
from models import db
from models.student import Student
from models.teacher import Teacher
from models.exam import Exam
from models.exam_record import ExamRecord
from utils.auth_utils import hash_password, check_password, generate_token
from datetime import datetime

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/api/teacher/login', methods=['POST'])
def teacher_login():
    data = request.get_json()
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()
    teacher = Teacher.query.filter_by(username=username).first()
    if not teacher or not check_password(password, teacher.password):
        return jsonify({'code': 401, 'message': 'Incorrect username or password'}), 401
    token = generate_token({'type': 'teacher', 'teacher_id': teacher.id,
                            'username': teacher.username, 'role': teacher.role}, 480)
    return jsonify({'code': 200, 'message': 'Login successful',
                    'data': {'token': token, 'teacher': teacher.to_dict()}})


@auth_bp.route('/api/student/login', methods=['POST'])
def student_login():
    data = request.get_json()
    student_no = (data.get('student_no') or '').strip()
    password = (data.get('password') or '').strip()

    student = Student.query.filter_by(student_no=student_no).first()
    if not student or not check_password(password, student.password):
        return jsonify({'code': 401, 'message': 'Incorrect student ID or password'}), 401

    # Find current running exam
    exam = Exam.query.filter_by(status='running').order_by(Exam.start_time.desc()).first()
    exam_status = exam.status if exam else 'none'

    # Get or create exam record
    record = None
    if exam:
        record = ExamRecord.query.filter_by(exam_id=exam.id, student_no=student_no).first()
        if not record:
            record = ExamRecord(exam_id=exam.id, student_no=student_no,
                                student_name=student.name or '', login_time=datetime.utcnow(),
                                status='logged_in')
            db.session.add(record)
            db.session.commit()
        elif record.status == 'pending':
            record.login_time = datetime.utcnow()
            record.status = 'logged_in'
            db.session.commit()

    token = generate_token({
        'type': 'student',
        'student_no': student_no,
        'exam_record_id': record.id if record else None,
    }, (exam.duration_minutes + 30) if exam else 120)

    return jsonify({'code': 200, 'message': 'Login successful', 'data': {
        'token': token,
        'student_no': student_no,
        'name': student.name,
        'name_required': not student.name,
        'exam_status': exam_status,
        'exam_record_id': record.id if record else None,
    }})


@auth_bp.route('/api/student/confirm-name', methods=['POST'])
def confirm_name():
    data = request.get_json()
    student_no = data.get('student_no', '').strip()
    name = data.get('name', '').strip()
    exam_record_id = data.get('exam_record_id')

    if not name:
        return jsonify({'code': 400, 'message': 'Name is required'}), 400

    student = Student.query.filter_by(student_no=student_no).first()
    if student:
        student.name = name

    record = None
    if exam_record_id:
        record = ExamRecord.query.get(exam_record_id)
        if record:
            record.student_name = name
            if not record.start_time:
                record.start_time = datetime.utcnow()
                record.status = 'answering'
            db.session.commit()

    return jsonify({'code': 200, 'message': 'Name confirmed',
                    'data': {'name': name, 'start_time': record.start_time.isoformat() if record and record.start_time else None}})
