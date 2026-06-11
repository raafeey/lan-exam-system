import os
from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from models import db
from config import Config
from extensions import socketio


def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)

    CORS(app, resources={r'/api/*': {'origins': '*'}},
         supports_credentials=True)

    db.init_app(app)
    socketio.init_app(app, cors_allowed_origins='*', async_mode='threading',
                      logger=False, engineio_logger=False)

    # Register blueprints
    from routes.auth import auth_bp
    from routes.students import students_bp
    from routes.teachers import teachers_bp
    from routes.papers import papers_bp
    from routes.exams import exams_bp
    from routes.exam_student import exam_student_bp
    from routes.monitoring import monitoring_bp
    from routes.grading import grading_bp
    from routes.results import results_bp

    for bp in [auth_bp, students_bp, teachers_bp, papers_bp, exams_bp,
               exam_student_bp, monitoring_bp, grading_bp, results_bp]:
        app.register_blueprint(bp)

    # Register socket events
    from sockets.events import register_socket_events
    register_socket_events(socketio)

    # Serve built frontend SPAs
    base = os.path.dirname(os.path.abspath(__file__))
    teacher_dist = os.path.join(base, '..', 'teacher-app', 'dist')
    student_dist = os.path.join(base, '..', 'student-app', 'dist')

    @app.route('/teacher', defaults={'path': ''})
    @app.route('/teacher/<path:path>')
    def serve_teacher(path):
        if path and os.path.exists(os.path.join(teacher_dist, path)):
            return send_from_directory(teacher_dist, path)
        return send_from_directory(teacher_dist, 'index.html')

    @app.route('/student', defaults={'path': ''})
    @app.route('/student/<path:path>')
    def serve_student(path):
        if path and os.path.exists(os.path.join(student_dist, path)):
            return send_from_directory(student_dist, path)
        return send_from_directory(student_dist, 'index.html')

    @app.route('/')
    def index():
        return jsonify({'message': 'LAN Exam System API', 'version': '1.0',
                        'teacher': '/teacher', 'student': '/student'})

    @app.route('/api/status')
    def status():
        import socket
        hostname = socket.gethostname()
        try:
            local_ip = socket.gethostbyname(hostname)
        except Exception:
            local_ip = '127.0.0.1'
        return jsonify({'code': 200, 'data': {
            'status': 'running',
            'local_ip': local_ip,
            'teacher_url': f'http://{local_ip}:5000/teacher',
            'student_url': f'http://{local_ip}:5000/student',
        }})

    return app


def init_db(app):
    with app.app_context():
        db.create_all()
        _seed_default_data(app)


def _seed_default_data(app):
    from models.teacher import Teacher
    from models.student import Student
    from utils.auth_utils import hash_password

    if not Teacher.query.filter_by(username='admin').first():
        admin = Teacher(
            username='admin',
            name='Administrator',
            password=hash_password('admin123'),
            role='admin',
        )
        db.session.add(admin)

    # Sample students for testing
    sample_students = [
        ('2024100101', 'Alice Johnson', 'Class A'),
        ('2024100102', 'Bob Smith', 'Class A'),
        ('2024100103', 'Charlie Brown', 'Class A'),
    ]
    for sno, name, cls in sample_students:
        if not Student.query.filter_by(student_no=sno).first():
            s = Student(student_no=sno, name=name, password=hash_password(sno[-5:]), class_name=cls)
            db.session.add(s)

    db.session.commit()


if __name__ == '__main__':
    app = create_app()
    init_db(app)
    print('\n' + '='*50)
    print('  LAN Exam System Server')
    print('  http://localhost:5000/teacher  (Teacher App)')
    print('  http://localhost:5000/student  (Student App)')
    print('  http://localhost:5000/api/status (Status)')
    print('='*50 + '\n')
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
