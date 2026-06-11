from datetime import datetime
from flask import Blueprint, request, jsonify
from models import db
from models.exam import Exam
from models.exam_record import ExamRecord
from models.answer import Answer
from models.question import Question
from utils.auth_utils import require_student_auth

exam_student_bp = Blueprint('exam_student', __name__)


@exam_student_bp.route('/api/exam/current', methods=['GET'])
def get_current_exam():
    exam = Exam.query.filter_by(status='running').order_by(Exam.start_time.desc()).first()
    if not exam:
        pending = Exam.query.filter_by(status='pending').order_by(Exam.created_at.desc()).first()
        if pending:
            return jsonify({'code': 200, 'data': {'status': 'pending', 'exam': pending.to_dict()}})
        return jsonify({'code': 200, 'data': {'status': 'none'}})
    return jsonify({'code': 200, 'data': {'status': 'running', 'exam': exam.to_dict()}})


@exam_student_bp.route('/api/exam/paper', methods=['GET'])
@require_student_auth
def get_paper():
    record_id = request.exam_record_id
    if not record_id:
        return jsonify({'code': 400, 'message': 'No active exam record'}), 400
    record = ExamRecord.query.get(record_id)
    if not record:
        return jsonify({'code': 404, 'message': 'Exam record not found'}), 404
    exam = Exam.query.get(record.exam_id)
    questions = Question.query.filter_by(paper_id=exam.paper_id).order_by(Question.sort_order).all()

    # Existing answers for resume
    existing_answers = {a.question_id: a.student_answer for a in
                        Answer.query.filter_by(exam_record_id=record_id).all()}

    questions_data = []
    for q in questions:
        qd = q.to_dict(include_answer=False)
        qd['saved_answer'] = existing_answers.get(q.id)
        questions_data.append(qd)

    return jsonify({'code': 200, 'data': {
        'exam': exam.to_dict(),
        'questions': questions_data,
        'record': {
            'id': record.id,
            'start_time': record.start_time.isoformat() if record.start_time else None,
            'last_question_index': record.last_question_index,
            'status': record.status,
            'remaining_seconds': record.remaining_seconds(exam.duration_minutes),
        }
    }})


@exam_student_bp.route('/api/exam/status', methods=['GET'])
@require_student_auth
def get_exam_status():
    record = ExamRecord.query.get(request.exam_record_id)
    if not record:
        return jsonify({'code': 404, 'message': 'Not found'}), 404
    exam = Exam.query.get(record.exam_id)
    return jsonify({'code': 200, 'data': {
        'status': record.status,
        'exam_status': exam.status,
        'remaining_seconds': record.remaining_seconds(exam.duration_minutes),
    }})


@exam_student_bp.route('/api/exam/auto-save', methods=['POST'])
@require_student_auth
def auto_save():
    data = request.get_json()
    record_id = request.exam_record_id
    record = ExamRecord.query.get(record_id)
    if not record or record.status in ('submitted', 'force_submitted'):
        return jsonify({'code': 400, 'message': 'Cannot save: exam already submitted'}), 400

    answers_data = data.get('answers', [])
    last_index = data.get('last_question_index', record.last_question_index)

    _upsert_answers(record_id, answers_data)
    record.last_question_index = last_index
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Saved'})


@exam_student_bp.route('/api/exam/submit', methods=['POST'])
@require_student_auth
def submit_exam():
    data = request.get_json()
    record_id = request.exam_record_id
    record = ExamRecord.query.get(record_id)
    if not record:
        return jsonify({'code': 404, 'message': 'Record not found'}), 404
    if record.status in ('submitted', 'force_submitted'):
        return jsonify({'code': 400, 'message': 'Already submitted'}), 400

    answers_data = data.get('answers', [])
    _upsert_answers(record_id, answers_data)
    record.status = 'submitted'
    record.submit_time = datetime.utcnow()
    db.session.commit()

    exam = Exam.query.get(record.exam_id)
    answered_count = Answer.query.filter(
        Answer.exam_record_id == record_id,
        Answer.student_answer.isnot(None),
        Answer.student_answer != ''
    ).count()
    total_count = Question.query.filter_by(paper_id=exam.paper_id).count()

    from extensions import socketio
    socketio.emit('student_submitted', {
        'student_no': record.student_no,
        'name': record.student_name,
        'exam_id': record.exam_id,
    }, room=f'monitor_{record.exam_id}')

    return jsonify({'code': 200, 'message': 'Submission successful', 'data': {
        'submit_time': record.submit_time.isoformat(),
        'answered_count': answered_count,
        'total_count': total_count,
    }})


@exam_student_bp.route('/api/exam/tab-switch', methods=['POST'])
@require_student_auth
def report_tab_switch():
    record = ExamRecord.query.get(request.exam_record_id)
    if not record:
        return jsonify({'code': 404}), 404
    record.tab_switch_count = (record.tab_switch_count or 0) + 1
    db.session.commit()

    from extensions import socketio
    socketio.emit('tab_switch_event', {
        'student_no': record.student_no,
        'name': record.student_name,
        'tab_switch_count': record.tab_switch_count,
        'exam_id': record.exam_id,
        'timestamp': datetime.utcnow().isoformat(),
    }, room=f'monitor_{record.exam_id}')
    return jsonify({'code': 200, 'data': {'tab_switch_count': record.tab_switch_count}})


@exam_student_bp.route('/api/exam/fullscreen-exit', methods=['POST'])
@require_student_auth
def report_fullscreen_exit():
    record = ExamRecord.query.get(request.exam_record_id)
    if record:
        record.fullscreen_exits = (record.fullscreen_exits or 0) + 1
        db.session.commit()
    return jsonify({'code': 200})


@exam_student_bp.route('/api/exam/paste-detected', methods=['POST'])
@require_student_auth
def report_paste():
    record = ExamRecord.query.get(request.exam_record_id)
    if record:
        record.paste_count = (record.paste_count or 0) + 1
        db.session.commit()
    return jsonify({'code': 200})


def _upsert_answers(record_id, answers_data):
    existing = {a.question_id: a for a in Answer.query.filter_by(exam_record_id=record_id).all()}
    for item in answers_data:
        qid = item.get('question_id')
        ans = item.get('answer')
        if qid is None:
            continue
        if qid in existing:
            existing[qid].student_answer = ans
        else:
            new_ans = Answer(exam_record_id=record_id, question_id=qid, student_answer=ans)
            db.session.add(new_ans)
