import os
import json
from flask import Blueprint, request, jsonify
from models import User, Notification
from werkzeug.exceptions import BadRequest
from typing import List

notifications_bp = Blueprint('notifications', __name__)

def create_notification(user_id: int, message: str) -> Notification:
    notification = Notification(user_id=user_id, message=message)
    notification.save()
    return notification

def get_user_notifications(user_id: int) -> List[Notification]:
    return Notification.query.filter_by(user_id=user_id).all()

@notifications_bp.route('/api/notifications', methods=['POST'])
def send_notification():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        message = data.get('message')

        if not user_id or not message:
            raise BadRequest("User ID and message are required.")

        notification = create_notification(user_id, message)
        return jsonify({'notification_id': notification.id, 'message': 'Notification sent successfully.'}), 201

    except BadRequest as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'An error occurred while sending notification: ' + str(e)}), 500

@notifications_bp.route('/api/notifications/<int:user_id>', methods=['GET'])
def retrieve_notifications(user_id: int):
    try:
        notifications = get_user_notifications(user_id)
        return jsonify([{'id': n.id, 'message': n.message} for n in notifications]), 200

    except Exception as e:
        return jsonify({'error': 'An error occurred while retrieving notifications: ' + str(e)}), 500

def register_routes(app):
    app.register_blueprint(notifications_bp)