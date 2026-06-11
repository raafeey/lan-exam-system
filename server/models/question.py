import json
from models import db

QUESTION_TYPES = ('single_choice', 'multiple_choice', 'true_false', 'fill_blank', 'short_answer', 'programming')

class Question(db.Model):
    __tablename__ = 'questions'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    paper_id = db.Column(db.String(20), db.ForeignKey('papers.paper_id'), nullable=False)
    question_no = db.Column(db.Integer, nullable=False)
    type = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)
    _options = db.Column('options', db.Text)
    answer = db.Column(db.Text)
    _keywords = db.Column('keywords', db.Text)
    score = db.Column(db.Numeric(5, 2), nullable=False)
    sort_order = db.Column(db.Integer, default=0)

    answers = db.relationship('Answer', backref='question', lazy=True)

    @property
    def options(self):
        return json.loads(self._options) if self._options else []

    @options.setter
    def options(self, value):
        self._options = json.dumps(value) if value else None

    @property
    def keywords(self):
        return json.loads(self._keywords) if self._keywords else []

    @keywords.setter
    def keywords(self, value):
        self._keywords = json.dumps(value) if value else None

    def to_dict(self, include_answer=False):
        data = {
            'id': self.id,
            'paper_id': self.paper_id,
            'question_no': self.question_no,
            'type': self.type,
            'content': self.content,
            'options': self.options,
            'score': float(self.score),
            'sort_order': self.sort_order,
        }
        if include_answer:
            data['answer'] = self.answer
            data['keywords'] = self.keywords
        return data

    def to_dict_teacher(self):
        d = self.to_dict(include_answer=True)
        return d
