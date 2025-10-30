from flask import Flask, render_template, send_from_directory, request
from flask_socketio import SocketIO, join_room, leave_room, emit
import random, string

app = Flask(__name__, static_folder="static", template_folder="templates")
socketio = SocketIO(app, cors_allowed_origins="*")

rooms = {}

def generate_room_id():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/lobby')
def lobby():
    return render_template('lobby.html')

@socketio.on('create_room')
def handle_create_room(data):
    username = data['username']
    room_id = generate_room_id()
    rooms[room_id] = {'players': [], 'started': False}
    join_room(room_id)
    rooms[room_id]['players'].append({'username': username, 'score': 0, 'sid': request.sid})
    emit('room_created', {'roomId': room_id, 'players': rooms[room_id]['players']}, room=request.sid)

@socketio.on('join_room')
def handle_join_room(data):
    room_id = data['roomId']
    username = data['username']
    if room_id not in rooms:
        emit('error', {'message': 'Room not found'})
        return
    if len(rooms[room_id]['players']) >= 6:
        emit('error', {'message': 'Room full'})
        return
    join_room(room_id)
    rooms[room_id]['players'].append({'username': username, 'score': 0, 'sid': request.sid})
    emit('player_list', {'players': rooms[room_id]['players']}, room=room_id)

@socketio.on('start_game')
def handle_start_game(data):
    room_id = data['roomId']
    roles = ["Raja", "Rani", "Chor", "Police", "Mantri", "Joker"]
    random.shuffle(roles)
    for i, player in enumerate(rooms[room_id]['players']):
        player['role'] = roles[i]
    rooms[room_id]['started'] = True
    emit('game_started', {'players': rooms[room_id]['players']}, room=room_id)

@socketio.on('update_score')
def handle_update_score(data):
    room_id = data['roomId']
    username = data['username']
    points = data['points']
    for player in rooms[room_id]['players']:
        if player['username'] == username:
            player['score'] += points
    emit('leaderboard', {'players': rooms[room_id]['players']}, room=room_id)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)
