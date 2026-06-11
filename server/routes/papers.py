import json
from datetime import datetime
from flask import Blueprint, request, jsonify
from models import db
from models.paper import Paper
from models.question import Question
from utils.auth_utils import require_teacher_auth
from utils.excel_parser import parse_paper_excel

papers_bp = Blueprint('papers', __name__)


def _next_paper_id():
    prefix = f"P{datetime.utcnow().strftime('%Y%m%d')}"
    count = Paper.query.filter(Paper.paper_id.like(f'{prefix}%')).count()
    return f"{prefix}{count + 1:03d}"


@papers_bp.route('/api/papers', methods=['GET'])
@require_teacher_auth
def list_papers():
    q = request.args.get('q', '')
    query = Paper.query
    if q:
        query = query.filter(Paper.title.ilike(f'%{q}%'))
    papers = query.order_by(Paper.created_at.desc()).all()
    return jsonify({'code': 200, 'data': [p.to_dict() for p in papers]})


@papers_bp.route('/api/papers/<paper_id>', methods=['GET'])
@require_teacher_auth
def get_paper(paper_id):
    paper = Paper.query.get_or_404(paper_id)
    return jsonify({'code': 200, 'data': paper.to_dict(include_questions=True)})


@papers_bp.route('/api/papers/<paper_id>/preview', methods=['GET'])
@require_teacher_auth
def preview_paper(paper_id):
    paper = Paper.query.get_or_404(paper_id)
    data = paper.to_dict()
    data['questions'] = [q.to_dict() for q in paper.questions]
    return jsonify({'code': 200, 'data': data})


@papers_bp.route('/api/papers', methods=['POST'])
@require_teacher_auth
def create_paper():
    data = request.get_json()
    paper_id = _next_paper_id()
    questions_data = data.pop('questions', [])
    total_score = sum(float(q.get('score', 0)) for q in questions_data)
    paper = Paper(
        paper_id=paper_id,
        title=data.get('title', 'Untitled'),
        description=data.get('description', ''),
        total_score=total_score,
        duration_minutes=int(data.get('duration_minutes', 90)),
        question_count=len(questions_data),
    )
    db.session.add(paper)
    _save_questions(paper_id, questions_data)
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Paper created', 'data': paper.to_dict(include_questions=True)})


@papers_bp.route('/api/papers/<paper_id>', methods=['PUT'])
@require_teacher_auth
def update_paper(paper_id):
    paper = Paper.query.get_or_404(paper_id)
    data = request.get_json()
    questions_data = data.pop('questions', None)
    if 'title' in data:
        paper.title = data['title']
    if 'description' in data:
        paper.description = data['description']
    if 'duration_minutes' in data:
        paper.duration_minutes = int(data['duration_minutes'])
    if questions_data is not None:
        Question.query.filter_by(paper_id=paper_id).delete()
        paper.total_score = sum(float(q.get('score', 0)) for q in questions_data)
        paper.question_count = len(questions_data)
        _save_questions(paper_id, questions_data)
    paper.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'code': 200, 'data': paper.to_dict(include_questions=True)})


@papers_bp.route('/api/papers/<paper_id>', methods=['DELETE'])
@require_teacher_auth
def delete_paper(paper_id):
    paper = Paper.query.get_or_404(paper_id)
    Question.query.filter_by(paper_id=paper_id).delete()
    db.session.delete(paper)
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Paper deleted'})


@papers_bp.route('/api/papers/<paper_id>/clone', methods=['POST'])
@require_teacher_auth
def clone_paper(paper_id):
    original = Paper.query.get_or_404(paper_id)
    new_id = _next_paper_id()
    clone = Paper(
        paper_id=new_id,
        title=f"Copy of {original.title}",
        description=original.description,
        total_score=original.total_score,
        duration_minutes=original.duration_minutes,
        question_count=original.question_count,
    )
    db.session.add(clone)
    for q in original.questions:
        new_q = Question(
            paper_id=new_id,
            question_no=q.question_no,
            type=q.type,
            content=q.content,
            score=q.score,
            sort_order=q.sort_order,
            answer=q.answer,
        )
        new_q.options = q.options
        new_q.keywords = q.keywords
        db.session.add(new_q)
    db.session.commit()
    return jsonify({'code': 200, 'message': 'Paper cloned', 'data': clone.to_dict(include_questions=True)})


@papers_bp.route('/api/papers/import', methods=['POST'])
@require_teacher_auth
def import_paper():
    if 'file' not in request.files:
        return jsonify({'code': 400, 'message': 'No file uploaded'}), 400
    try:
        parsed = parse_paper_excel(request.files['file'].stream)
    except Exception as e:
        return jsonify({'code': 400, 'message': f'Failed to parse file: {e}'}), 400

    paper_id = _next_paper_id()
    questions_data = parsed['questions']
    total_score = sum(float(q.get('score', 0)) for q in questions_data)
    paper = Paper(
        paper_id=paper_id,
        title=parsed['title'],
        total_score=total_score,
        duration_minutes=parsed.get('duration_minutes', 90),
        question_count=len(questions_data),
    )
    db.session.add(paper)
    _save_questions(paper_id, questions_data)
    db.session.commit()
    return jsonify({'code': 200, 'message': f'Import successful, {len(questions_data)} questions imported',
                    'data': paper.to_dict(include_questions=True)})


@papers_bp.route('/api/papers/import/preview', methods=['POST'])
@require_teacher_auth
def preview_import():
    if 'file' not in request.files:
        return jsonify({'code': 400, 'message': 'No file uploaded'}), 400
    try:
        parsed = parse_paper_excel(request.files['file'].stream)
    except Exception as e:
        return jsonify({'code': 400, 'message': f'Failed to parse file: {e}'}), 400
    return jsonify({'code': 200, 'data': parsed})


def _save_questions(paper_id, questions_data):
    for i, qd in enumerate(questions_data):
        q = Question(
            paper_id=paper_id,
            question_no=i + 1,
            type=qd.get('type', 'short_answer'),
            content=qd.get('content', ''),
            score=float(qd.get('score', 0)),
            sort_order=i,
            answer=qd.get('answer', ''),
        )
        q.options = qd.get('options', [])
        q.keywords = qd.get('keywords', [])
        db.session.add(q)
