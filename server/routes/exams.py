from datetime import datetime
from flask import Blueprint, request, jsonify
from models import db
from models.exam import Exam
from models.exam_record import ExamRecord
from models.answer import Answer
from models.question import Question
from models.student import Student
from utils.auth_utils import require_teacher_auth
from utils.grading_engine import run_auto_grading, is_auto_gradable

exams_bp = Blueprint('exams', __name__)


@exams_bp.route('/api/exams', methods=['GET'])
@require_teacher_auth
def list_exams():
    exams = Exam.query.order_by(Exam.created_at.desc()).all()
    result = []
    for exam in exams:
        d = exam.to_dict()
        d['record_count'] = ExamRecord.query.filter_by(exam_id=exam.id).count()
        d['submitted_count'] = ExamRecord.query.filter(
            ExamRecord.exam_id == exam.id,
            ExamRecord.status.in_(['submitted', 'force_submitted'])
        ).count()
        result.append(d)
    return jsonify({'code': 200, 'data': result})


@exams_bp.route('/api/exams/<int:exam_id>', methods=['GET'])
@require_teacher_auth
def get_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    return jsonify({'code': 200, 'data': exam.to_dict()})


@exams_bp.route('/api/exams', methods=['POST'])
@require_teacher_auth
def create_exam():
    data = request.get_json()
    exam = Exam(
        exam_name=data.get('exam_name', 'Exam'),
        paper_id=data['paper_id'],
        duration_minutes=int(data.get('duration_minutes', 90)),
        login_deadline=int(data.get('login_deadline', 10)),
        allow_late_login=data.get('allow_late_login', False),
    )
    db.session.add(exam)
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Exam created', 'data': exam.to_dict()})


@exams_bp.route('/api/exams/<int:exam_id>/start', methods=['POST'])
@require_teacher_auth
def start_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.status != 'pending':
        return jsonify({'code': 400, 'message': 'Exam is not in pending state'}), 400
    exam.status = 'running'
    exam.start_time = datetime.utcnow()
    db.session.commit()

    # Notify via socket
    from extensions import socketio
    socketio.emit('exam_status_change', {'exam_id': exam_id, 'status': 'running'},
                  room=f'monitor_{exam_id}')
    return jsonify({'code': 200, 'message': 'Exam started', 'data': exam.to_dict()})


@exams_bp.route('/api/exams/<int:exam_id>/end', methods=['POST'])
@require_teacher_auth
def end_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.status != 'running':
        return jsonify({'code': 400, 'message': 'Exam is not running'}), 400
    exam.status = 'ended'
    exam.end_time = datetime.utcnow()

    # Force submit anyone still answering
    pending_records = ExamRecord.query.filter(
        ExamRecord.exam_id == exam_id,
        ExamRecord.status.in_(['answering', 'logged_in'])
    ).all()
    for record in pending_records:
        record.status = 'force_submitted'
        record.submit_time = datetime.utcnow()

    db.session.commit()
    _trigger_auto_grading(exam_id)

    from extensions import socketio
    socketio.emit('exam_status_change', {'exam_id': exam_id, 'status': 'ended'},
                  room=f'monitor_{exam_id}')
    return jsonify({'code': 200, 'message': 'Exam ended and auto-grading triggered'})


@exams_bp.route('/api/exams/<int:exam_id>/force-submit', methods=['POST'])
@require_teacher_auth
def force_submit(exam_id):
    data = request.get_json()
    student_no = data.get('student_no')
    record = ExamRecord.query.filter_by(exam_id=exam_id, student_no=student_no).first()
    if not record:
        return jsonify({'code': 404, 'message': 'Student record not found'}), 404
    if record.status in ('submitted', 'force_submitted'):
        return jsonify({'code': 400, 'message': 'Already submitted'}), 400
    record.status = 'force_submitted'
    record.submit_time = datetime.utcnow()
    db.session.commit()

    exam = Exam.query.get(exam_id)
    _auto_grade_record(record, exam.paper_id)

    from extensions import socketio
    socketio.emit('student_update', _record_summary(record, exam.duration_minutes),
                  room=f'monitor_{exam_id}')
    return jsonify({'code': 200, 'message': 'Force submitted'})


def _trigger_auto_grading(exam_id):
    exam = Exam.query.get(exam_id)
    if not exam:
        return
    records = ExamRecord.query.filter_by(exam_id=exam_id).all()
    for record in records:
        _auto_grade_record(record, exam.paper_id)
    db.session.commit()


def _auto_grade_record(record, paper_id):
    questions = Question.query.filter_by(paper_id=paper_id).all()
    answers = Answer.query.filter_by(exam_record_id=record.id).all()
    answers_map = {a.question_id: a for a in answers}
    updated = run_auto_grading(record, questions, answers_map)
    obj_score = sum(float(a.score_obtained or 0) for a in answers if is_auto_gradable(
        next((q.type for q in questions if q.id == a.question_id), '')))
    record.objective_score = obj_score
    record.total_score = float(record.objective_score or 0) + float(record.subjective_score or 0)


def _record_summary(record, duration_minutes):
    return {
        'student_no': record.student_no,
        'student_name': record.student_name,
        'status': record.status,
        'tab_switch_count': record.tab_switch_count or 0,
        'remaining_seconds': record.remaining_seconds(duration_minutes),
        'answered_count': len([a for a in record.answers if a.student_answer]),
        'total_score': float(record.total_score or 0),
    }
