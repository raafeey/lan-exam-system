from flask_socketio import join_room, leave_room, emit


def register_socket_events(socketio):

    @socketio.on('connect')
    def on_connect():
        pass

    @socketio.on('join_monitor')
    def on_join_monitor(data):
        exam_id = data.get('exam_id')
        if exam_id:
            join_room(f'monitor_{exam_id}')
            emit('joined', {'room': f'monitor_{exam_id}'})

    @socketio.on('leave_monitor')
    def on_leave_monitor(data):
        exam_id = data.get('exam_id')
        if exam_id:
            leave_room(f'monitor_{exam_id}')

    @socketio.on('disconnect')
    def on_disconnect():
        pass
