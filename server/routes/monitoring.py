from flask import Blueprint, request, jsonify
from models.exam import Exam
from models.exam_record import ExamRecord
from models.student import Student
from models.question import Question
from utils.auth_utils import require_teacher_auth

monitoring_bp = Blueprint('monitoring', __name__)


@monitoring_bp.route('/api/teacher/monitor', methods=['GET'])
@require_teacher_auth
def get_monitor():
    exam_id = request.args.get('exam_id', type=int)
    if not exam_id:
        exam = Exam.query.filter_by(status='running').order_by(Exam.start_time.desc()).first()
        if not exam:
            return jsonify({'code': 404, 'message': 'No running exam'}), 404
        exam_id = exam.id
    else:
        exam = Exam.query.get_or_404(exam_id)

    students = Student.query.all()
    records_map = {r.student_no: r for r in ExamRecord.query.filter_by(exam_id=exam_id).all()}
    total_questions = Question.query.filter_by(paper_id=exam.paper_id).count()

    student_list = []
    for s in students:
        record = records_map.get(s.student_no)
        if record:
            entry = record.to_dict(exam.duration_minutes)
            entry['class_name'] = s.class_name or ''
            entry['total_questions'] = total_questions
        else:
            entry = {
                'student_no': s.student_no,
                'student_name': s.name or '',
                'class_name': s.class_name or '',
                'status': 'pending',
                'tab_switch_count': 0,
                'fullscreen_exits': 0,
                'paste_count': 0,
                'answered_count': 0,
                'total_questions': total_questions,
                'remaining_seconds': exam.duration_minutes * 60,
                'login_time': None,
                'submit_time': None,
            }
        student_list.append(entry)

    # Summary stats
    statuses = [e['status'] for e in student_list]
    summary = {
        'total_students': len(student_list),
        'logged_in': sum(1 for s in statuses if s in ('logged_in', 'answering')),
        'answering': sum(1 for s in statuses if s == 'answering'),
        'submitted': sum(1 for s in statuses if s in ('submitted', 'force_submitted')),
        'not_logged_in': sum(1 for s in statuses if s == 'pending'),
        'force_submitted': sum(1 for s in statuses if s == 'force_submitted'),
    }

    return jsonify({'code': 200, 'data': {
        'exam': exam.to_dict(),
        'summary': summary,
        'students': student_list,
    }})


@monitoring_bp.route('/api/teacher/stats', methods=['GET'])
@require_teacher_auth
def get_stats():
    from models.paper import Paper
    total_students = Student.query.count()
    total_papers = Paper.query.count()
    total_exams = Exam.query.count()
    running_exam = Exam.query.filter_by(status='running').first()
    return jsonify({'code': 200, 'data': {
        'total_students': total_students,
        'total_papers': total_papers,
        'total_exams': total_exams,
        'running_exam': running_exam.to_dict() if running_exam else None,
    }})
