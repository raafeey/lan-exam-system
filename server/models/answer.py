from datetime import datetime
from models import db

class Answer(db.Model):
    __tablename__ = 'answers'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    exam_record_id = db.Column(db.Integer, db.ForeignKey('exam_records.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    student_answer = db.Column(db.Text)
    score_obtained = db.Column(db.Numeric(5, 2), default=0)
    is_correct = db.Column(db.Boolean)
    graded_by = db.Column(db.String(20), default='auto')  # auto / manual
    flagged = db.Column(db.Boolean, default=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'exam_record_id': self.exam_record_id,
            'question_id': self.question_id,
            'student_answer': self.student_answer,
            'score_obtained': float(self.score_obtained or 0),
            'is_correct': self.is_correct,
            'graded_by': self.graded_by,
            'flagged': self.flagged,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
