from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from models import User, Ride, db
import os
import json

admin_bp = Blueprint('admin', __name__)

def create_directory(path):
    if not os.path.exists(path):
        os.makedirs(path)

def load_data(file_path):
    if os.path.exists(file_path):
        with open(file_path, 'r') as file:
            return json.load(file)
    return {}

def save_data(file_path, data):
    with open(file_path, 'w') as file:
        json.dump(data, file, indent=4)

@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard():
    try:
        users = User.query.all()
        rides = Ride.query.all()
        return jsonify({
            'users': [user.to_dict() for user in users],
            'rides': [ride.to_dict() for ride in rides]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    try:
        users = User.query.all()
        return jsonify([user.to_dict() for user in users]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    try:
        user = User.query.get(user_id)
        if user is None:
            return jsonify({'error': 'User not found'}), 404
        db.session.delete(user)
        db.session.commit()
        return jsonify({'message': 'User deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/rides', methods=['GET'])
@jwt_required()
def get_rides():
    try:
        rides = Ride.query.all()
        return jsonify([ride.to_dict() for ride in rides]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/rides/<int:ride_id>', methods=['DELETE'])
@jwt_required()
def delete_ride(ride_id):
    try:
        ride = Ride.query.get(ride_id)
        if ride is None:
            return jsonify({'error': 'Ride not found'}), 404
        db.session.delete(ride)
        db.session.commit()
        return jsonify({'message': 'Ride deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def register_routes(app):
    app.register_blueprint(admin_bp, url_prefix='/api/admin')

create_directory('data')
create_directory('logs')
admin_data_path = 'data/admin_data.json'
admin_data = load_data(admin_data_path)
save_data(admin_data_path, admin_data)