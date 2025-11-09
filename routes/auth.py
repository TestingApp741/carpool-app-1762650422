from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import User, db
from flask_jwt_extended import create_access_token, jwt_required, jwt_refresh_token_required
import os
import json

auth_bp = Blueprint('auth', __name__)

def create_user(data):
    hashed_password = generate_password_hash(data['password'], method='sha256')
    new_user = User(email=data['email'], password=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    return new_user

def find_user_by_email(email):
    return User.query.filter_by(email=email).first()

@auth_bp.route('/register', methods=['POST'])
def register_route():
    data = request.get_json()
    if not data or 'email' not in data or 'password' not in data:
        return jsonify({"msg": "Missing email or password"}), 400

    if find_user_by_email(data['email']):
        return jsonify({"msg": "User already exists"}), 409

    try:
        user = create_user(data)
        return jsonify({"msg": "User created", "user_id": user.id}), 201
    except Exception as e:
        return jsonify({"msg": str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login_route():
    data = request.get_json()
    if not data or 'email' not in data or 'password' not in data:
        return jsonify({"msg": "Missing email or password"}), 400

    user = find_user_by_email(data['email'])
    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({"msg": "Bad email or password"}), 401

    access_token = create_access_token(identity=user.id)
    return jsonify(access_token=access_token), 200

@auth_bp.route('/protected', methods=['GET'])
@jwt_required()
def protected_route():
    return jsonify(msg="Access granted"), 200

def ensure_data_directory_exists():
    if not os.path.exists('data'):
        os.makedirs('data')

def save_user_data(user):
    ensure_data_directory_exists()
    user_data_path = os.path.join('data', 'users.json')
    if os.path.exists(user_data_path):
        with open(user_data_path, 'r') as f:
            users_data = json.load(f)
    else:
        users_data = {}

    users_data[user.id] = {'email': user.email}
    with open(user_data_path, 'w') as f:
        json.dump(users_data, f)

@auth_bp.after_request
def after_request(response):
    if response.status_code == 201 and 'user_id' in response.json:
        user_id = response.json['user_id']
        user = User.query.get(user_id)
        save_user_data(user)
    return response

def init_app(app):
    app.register_blueprint(auth_bp)