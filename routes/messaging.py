from flask import Blueprint, request, jsonify, g
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
import os
import json

db = SQLAlchemy()
messaging_bp = Blueprint('messaging', __name__)

class Message(db.Model):
    __tablename__ = 'messages'

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.String(500), nullable=False)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())

def authenticate_user(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Authentication token is missing.'}), 401
        user = verify_token(token)
        if not user:
            return jsonify({'error': 'Invalid authentication token.'}), 401
        g.user = user
        return f(*args, **kwargs)
    return decorated_function

def verify_token(token):
    # Placeholder for token verification logic
    return {'id': 1}  # Simulated user object

@messaging_bp.route('/messages', methods=['POST'])
@authenticate_user
def send_message():
    data = request.get_json()
    content = data.get('content')
    receiver_id = data.get('receiver_id')

    if not content or not receiver_id:
        return jsonify({'error': 'Content and receiver_id are required.'}), 400

    try:
        message = Message(sender_id=g.user['id'], receiver_id=receiver_id, content=content)
        db.session.add(message)
        db.session.commit()
        return jsonify({'message': 'Message sent successfully.'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@messaging_bp.route('/messages/<int:user_id>', methods=['GET'])
@authenticate_user
def retrieve_messages(user_id):
    try:
        messages = Message.query.filter(
            (Message.sender_id == g.user['id']) | (Message.receiver_id == g.user['id'])
        ).all()
        return jsonify([{
            'id': msg.id,
            'sender_id': msg.sender_id,
            'receiver_id': msg.receiver_id,
            'content': msg.content,
            'timestamp': msg.timestamp.isoformat()
        } for msg in messages]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def register_routes(app):
    app.register_blueprint(messaging_bp, url_prefix='/api') 

def create_data_directory():
    if not os.path.exists('data'):
        os.makedirs('data')

def save_messages_to_json(messages):
    create_data_directory()
    with open('data/messages.json', 'w') as f:
        json.dump([msg.to_dict() for msg in messages], f)

Message.to_dict = lambda self: {
    'id': self.id,
    'sender_id': self.sender_id,
    'receiver_id': self.receiver_id,
    'content': self.content,
    'timestamp': self.timestamp.isoformat()
}