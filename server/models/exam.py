from datetime import datetime
from models import db

class Exam(db.Model):
    __tablename__ = 'exams'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    exam_name = db.Column(db.String(200), nullable=False)
    paper_id = db.Column(db.String(20), db.ForeignKey('papers.paper_id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending / running / ended
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    duration_minutes = db.Column(db.Integer, default=90)
    login_deadline = db.Column(db.Integer, default=10)
    allow_late_login = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    records = db.relationship('ExamRecord', backref='exam', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'exam_name': self.exam_name,
            'paper_id': self.paper_id,
            'status': self.status,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration_minutes': self.duration_minutes,
            'login_deadline': self.login_deadline,
            'allow_late_login': self.allow_late_login,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
