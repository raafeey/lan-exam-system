from datetime import datetime
from models import db

class ExamRecord(db.Model):
    __tablename__ = 'exam_records'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    student_no = db.Column(db.String(20), db.ForeignKey('students.student_no'), nullable=False)
    student_name = db.Column(db.String(50), nullable=False, default='')
    login_time = db.Column(db.DateTime)
    start_time = db.Column(db.DateTime)  # individual countdown start
    last_question_index = db.Column(db.Integer, default=0)
    submit_time = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='pending')
    # pending / logged_in / answering / submitted / force_submitted
    objective_score = db.Column(db.Numeric(6, 2), default=0)
    subjective_score = db.Column(db.Numeric(6, 2), default=0)
    total_score = db.Column(db.Numeric(6, 2), default=0)
    is_graded = db.Column(db.Boolean, default=False)
    tab_switch_count = db.Column(db.Integer, default=0)
    fullscreen_exits = db.Column(db.Integer, default=0)
    paste_count = db.Column(db.Integer, default=0)

    answers = db.relationship('Answer', backref='exam_record', lazy=True)

    def remaining_seconds(self, duration_minutes):
        if not self.start_time:
            return duration_minutes * 60
        elapsed = (datetime.utcnow() - self.start_time).total_seconds()
        remaining = duration_minutes * 60 - elapsed
        return max(0, int(remaining))

    def to_dict(self, duration_minutes=90):
        return {
            'id': self.id,
            'exam_id': self.exam_id,
            'student_no': self.student_no,
            'student_name': self.student_name,
            'login_time': self.login_time.isoformat() if self.login_time else None,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'submit_time': self.submit_time.isoformat() if self.submit_time else None,
            'status': self.status,
            'last_question_index': self.last_question_index,
            'objective_score': float(self.objective_score or 0),
            'subjective_score': float(self.subjective_score or 0),
            'total_score': float(self.total_score or 0),
            'is_graded': self.is_graded,
            'tab_switch_count': self.tab_switch_count or 0,
            'fullscreen_exits': self.fullscreen_exits or 0,
            'paste_count': self.paste_count or 0,
            'remaining_seconds': self.remaining_seconds(duration_minutes),
            'answered_count': len([a for a in self.answers if a.student_answer]),
        }
