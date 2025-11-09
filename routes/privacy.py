from flask import Blueprint, request, jsonify
from flask_login import current_user, login_required
import os
import json

privacy_bp = Blueprint('privacy', __name__)

PRIVACY_SETTINGS_FILE = 'data/privacy_settings.json'

def load_privacy_settings():
    if not os.path.exists(PRIVACY_SETTINGS_FILE):
        return {}
    with open(PRIVACY_SETTINGS_FILE, 'r') as file:
        return json.load(file)

def save_privacy_settings(settings):
    os.makedirs(os.path.dirname(PRIVACY_SETTINGS_FILE), exist_ok=True)
    with open(PRIVACY_SETTINGS_FILE, 'w') as file:
        json.dump(settings, file, indent=4)

@privacy_bp.route('/api/privacy', methods=['GET'])
@login_required
def get_privacy_settings():
    try:
        settings = load_privacy_settings()
        user_settings = settings.get(str(current_user.id), {})
        return jsonify(user_settings), 200
    except Exception as e:
        return jsonify({'error': 'An error occurred while retrieving privacy settings: ' + str(e)}), 500

@privacy_bp.route('/api/privacy', methods=['POST'])
@login_required
def update_privacy_settings():
    try:
        data = request.json
        if not isinstance(data, dict):
            return jsonify({'error': 'Invalid input format. Expected a JSON object.'}), 400
        
        settings = load_privacy_settings()
        settings[str(current_user.id)] = data
        save_privacy_settings(settings)
        return jsonify({'message': 'Privacy settings updated successfully.'}), 200
    except Exception as e:
        return jsonify({'error': 'An error occurred while updating privacy settings: ' + str(e)}), 500

def register_routes(app):
    app.register_blueprint(privacy_bp, url_prefix='/api')