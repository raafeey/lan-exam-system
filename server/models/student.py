from datetime import datetime
from models import db

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_no = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(50))
    password = db.Column(db.String(255), nullable=False)
    class_name = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    exam_records = db.relationship('ExamRecord', backref='student', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'student_no': self.student_no,
            'name': self.name,
            'class_name': self.class_name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
