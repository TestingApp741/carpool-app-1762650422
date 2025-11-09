from flask import Blueprint, request, jsonify
from models import db, Ride, User
from services.rides import RideService
from flask_jwt_extended import jwt_required, get_jwt_identity

rides_bp = Blueprint('rides', __name__)
ride_service = RideService()

@rides_bp.route('/rides', methods=['POST'])
@jwt_required()
def create_ride():
    current_user_id = get_jwt_identity()
    data = request.get_json()

    try:
        departure_location = data['departure_location']
        arrival_location = data['arrival_location']
        departure_time = data['departure_time']
        available_seats = data['available_seats']

        ride = ride_service.create_ride(current_user_id, departure_location, arrival_location, departure_time, available_seats)
        return jsonify({'message': 'Ride created successfully', 'ride_id': ride.id}), 201

    except KeyError as e:
        return jsonify({'error': f'Missing field: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@rides_bp.route('/rides/<int:ride_id>', methods=['PUT'])
@jwt_required()
def edit_ride(ride_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()

    try:
        ride = ride_service.get_ride_by_id(ride_id)

        if ride.driver_id != current_user_id:
            return jsonify({'error': 'Unauthorized to edit this ride'}), 403

        ride_service.update_ride(ride, data)
        return jsonify({'message': 'Ride updated successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@rides_bp.route('/rides/<int:ride_id>', methods=['DELETE'])
@jwt_required()
def delete_ride(ride_id):
    current_user_id = get_jwt_identity()

    try:
        ride = ride_service.get_ride_by_id(ride_id)

        if ride.driver_id != current_user_id:
            return jsonify({'error': 'Unauthorized to delete this ride'}), 403

        ride_service.delete_ride(ride)
        return jsonify({'message': 'Ride deleted successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@rides_bp.route('/rides', methods=['GET'])
@jwt_required()
def get_rides():
    current_user_id = get_jwt_identity()
    try:
        rides = ride_service.get_rides_by_user(current_user_id)
        return jsonify([ride.to_dict() for ride in rides]), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@rides_bp.route('/rides/search', methods=['GET'])
@jwt_required()
def search_rides():
    departure_location = request.args.get('departure_location')
    arrival_location = request.args.get('arrival_location')
    departure_time = request.args.get('departure_time')

    try:
        rides = ride_service.search_rides(departure_location, arrival_location, departure_time)
        return jsonify([ride.to_dict() for ride in rides]), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

def register_routes(app):
    app.register_blueprint(rides_bp, url_prefix='/api')