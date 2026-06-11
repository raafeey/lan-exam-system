from datetime import datetime
from models import db

class Paper(db.Model):
    __tablename__ = 'papers'
    paper_id = db.Column(db.String(20), primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    total_score = db.Column(db.Numeric(6, 2), nullable=False)
    duration_minutes = db.Column(db.Integer, default=90)
    question_count = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    questions = db.relationship('Question', backref='paper', lazy=True, order_by='Question.sort_order')
    exams = db.relationship('Exam', backref='paper', lazy=True)

    def to_dict(self, include_questions=False):
        data = {
            'paper_id': self.paper_id,
            'title': self.title,
            'description': self.description,
            'total_score': float(self.total_score),
            'duration_minutes': self.duration_minutes,
            'question_count': self.question_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_questions:
            data['questions'] = [q.to_dict() for q in self.questions]
        return data
