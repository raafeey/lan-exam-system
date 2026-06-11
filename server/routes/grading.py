from flask import Blueprint, request, jsonify
from models import db
from models.answer import Answer
from models.exam_record import ExamRecord
from models.question import Question
from models.exam import Exam
from utils.auth_utils import require_teacher_auth
from utils.grading_engine import grade_answer, is_auto_gradable

grading_bp = Blueprint('grading', __name__)


@grading_bp.route('/api/grading/manual', methods=['POST'])
@require_teacher_auth
def manual_grade():
    data = request.get_json()
    record_id = data.get('record_id')
    question_id = data.get('question_id')
    score = float(data.get('score', 0))
    flagged = data.get('flagged', False)

    record = ExamRecord.query.get_or_404(record_id)
    question = Question.query.get_or_404(question_id)
    max_score = float(question.score)
    score = min(score, max_score)

    answer = Answer.query.filter_by(exam_record_id=record_id, question_id=question_id).first()
    if not answer:
        answer = Answer(exam_record_id=record_id, question_id=question_id, student_answer='')
        db.session.add(answer)

    answer.score_obtained = score
    answer.graded_by = 'manual'
    answer.flagged = flagged
    if score > 0:
        answer.is_correct = True
    elif score == 0:
        answer.is_correct = False

    # Recalculate scores
    all_answers = Answer.query.filter_by(exam_record_id=record_id).all()
    questions = Question.query.filter_by(paper_id=Exam.query.get(record.exam_id).paper_id).all()
    q_type_map = {q.id: q.type for q in questions}

    obj_score = sum(float(a.score_obtained or 0) for a in all_answers
                    if is_auto_gradable(q_type_map.get(a.question_id, '')))
    subj_score = sum(float(a.score_obtained or 0) for a in all_answers
                     if not is_auto_gradable(q_type_map.get(a.question_id, '')))

    record.objective_score = obj_score
    record.subjective_score = subj_score
    record.total_score = obj_score + subj_score

    # Check if fully graded (all subjective questions have been manually graded)
    subj_questions = [q for q in questions if not is_auto_gradable(q.type)]
    graded_subj = {a.question_id for a in all_answers if a.graded_by == 'manual'}
    record.is_graded = all(q.id in graded_subj for q in subj_questions)

    db.session.commit()
    return jsonify({'code': 200, 'message': 'Graded', 'data': {
        'objective_score': float(record.objective_score),
        'subjective_score': float(record.subjective_score),
        'total_score': float(record.total_score),
        'is_graded': record.is_graded,
    }})


@grading_bp.route('/api/grading/auto', methods=['POST'])
@require_teacher_auth
def trigger_auto_grade():
    data = request.get_json()
    exam_id = data.get('exam_id')
    exam = Exam.query.get_or_404(exam_id)
    records = ExamRecord.query.filter_by(exam_id=exam_id).all()
    questions = Question.query.filter_by(paper_id=exam.paper_id).all()
    total = 0
    for record in records:
        answers = Answer.query.filter_by(exam_record_id=record.id).all()
        answers_map = {a.question_id: a for a in answers}
        from utils.grading_engine import run_auto_grading
        run_auto_grading(record, questions, answers_map)
        obj = sum(float(a.score_obtained or 0) for a in answers
                  if is_auto_gradable(next((q.type for q in questions if q.id == a.question_id), '')))
        record.objective_score = obj
        record.total_score = float(record.objective_score or 0) + float(record.subjective_score or 0)
        total += 1
    db.session.commit()
    return jsonify({'code': 200, 'message': f'Auto-graded {total} records'})


@grading_bp.route('/api/grading/record/<int:record_id>', methods=['GET'])
@require_teacher_auth
def get_record_answers(record_id):
    record = ExamRecord.query.get_or_404(record_id)
    exam = Exam.query.get(record.exam_id)
    questions = Question.query.filter_by(paper_id=exam.paper_id).order_by(Question.sort_order).all()
    answers_map = {a.question_id: a for a in Answer.query.filter_by(exam_record_id=record_id).all()}

    result = []
    for q in questions:
        answer = answers_map.get(q.id)
        result.append({
            'question': q.to_dict_teacher(),
            'answer': answer.to_dict() if answer else None,
        })
    return jsonify({'code': 200, 'data': {
        'record': record.to_dict(exam.duration_minutes),
        'items': result,
    }})
