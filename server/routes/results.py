from flask import Blueprint, request, jsonify, Response
from models.exam import Exam
from models.exam_record import ExamRecord
from models.student import Student
from utils.auth_utils import require_teacher_auth
from utils.excel_parser import export_results_excel
from utils.pdf_export import export_results_pdf

results_bp = Blueprint('results', __name__)


def _build_results(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    records = ExamRecord.query.filter_by(exam_id=exam_id).all()
    students_map = {s.student_no: s for s in Student.query.all()}
    result = []
    for r in records:
        student = students_map.get(r.student_no)
        result.append({
            'record_id': r.id,
            'student_no': r.student_no,
            'student_name': r.student_name,
            'class_name': student.class_name if student else '',
            'objective_score': float(r.objective_score or 0),
            'subjective_score': float(r.subjective_score or 0),
            'total_score': float(r.total_score or 0),
            'status': r.status,
            'is_graded': r.is_graded,
            'submit_time': r.submit_time.isoformat() if r.submit_time else None,
            'tab_switch_count': r.tab_switch_count or 0,
        })
    return exam, result


@results_bp.route('/api/teacher/results', methods=['GET'])
@require_teacher_auth
def get_results():
    exam_id = request.args.get('exam_id', type=int)
    if not exam_id:
        return jsonify({'code': 400, 'message': 'exam_id required'}), 400
    exam, result = _build_results(exam_id)
    scores = [r['total_score'] for r in result if r['status'] in ('submitted', 'force_submitted')]
    stats = {}
    if scores:
        pass_threshold = float(exam.paper.total_score) * 0.6
        stats = {
            'count': len(scores),
            'average': round(sum(scores) / len(scores), 2),
            'highest': max(scores),
            'lowest': min(scores),
            'pass_rate': round(sum(1 for s in scores if s >= pass_threshold) / len(scores) * 100, 1),
        }
    return jsonify({'code': 200, 'data': {'exam': exam.to_dict(), 'records': result, 'stats': stats}})


@results_bp.route('/api/teacher/results/<int:exam_id>/export', methods=['GET'])
@require_teacher_auth
def export_excel(exam_id):
    exam, result = _build_results(exam_id)
    data = export_results_excel(exam.exam_name, result)
    return Response(data, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': f'attachment; filename=results_{exam_id}.xlsx'})


@results_bp.route('/api/teacher/results/<int:exam_id>/export-pdf', methods=['GET'])
@require_teacher_auth
def export_pdf(exam_id):
    exam, result = _build_results(exam_id)
    data = export_results_pdf(exam.exam_name, result)
    return Response(data, mimetype='application/pdf',
                    headers={'Content-Disposition': f'attachment; filename=results_{exam_id}.pdf'})
