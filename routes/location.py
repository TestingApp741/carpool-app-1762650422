from flask import Blueprint, request, jsonify
from models import Location, User
from services.location_service import LocationService
import os
import json

location_bp = Blueprint('location', __name__)

DATA_DIR = 'data/locations'
DATA_FILE = os.path.join(DATA_DIR, 'locations.json')

def ensure_data_directory():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def load_locations():
    ensure_data_directory()
    if not os.path.isfile(DATA_FILE):
        with open(DATA_FILE, 'w') as f:
            json.dump([], f)
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_locations(locations):
    with open(DATA_FILE, 'w') as f:
        json.dump(locations, f)

@location_bp.route('/api/locations', methods=['POST'])
def create_location():
    try:
        data = request.json
        user_id = data.get('user_id')
        address = data.get('address')
        latitude = data.get('latitude')
        longitude = data.get('longitude')

        if not all([user_id, address, latitude, longitude]):
            return jsonify({'error': 'Missing required fields'}), 400

        location = Location(user_id=user_id, address=address, latitude=latitude, longitude=longitude)
        locations = load_locations()
        locations.append(location.to_dict())
        save_locations(locations)

        return jsonify(location.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@location_bp.route('/api/locations/<int:location_id>', methods=['GET'])
def get_location(location_id):
    try:
        locations = load_locations()
        location = next((loc for loc in locations if loc['id'] == location_id), None)

        if location is None:
            return jsonify({'error': 'Location not found'}), 404

        return jsonify(location), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@location_bp.route('/api/locations/<int:location_id>', methods=['PUT'])
def update_location(location_id):
    try:
        data = request.json
        locations = load_locations()
        location = next((loc for loc in locations if loc['id'] == location_id), None)

        if location is None:
            return jsonify({'error': 'Location not found'}), 404

        if 'address' in data:
            location['address'] = data['address']
        if 'latitude' in data:
            location['latitude'] = data['latitude']
        if 'longitude' in data:
            location['longitude'] = data['longitude']

        save_locations(locations)
        return jsonify(location), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@location_bp.route('/api/locations/<int:location_id>', methods=['DELETE'])
def delete_location(location_id):
    try:
        locations = load_locations()
        locations = [loc for loc in locations if loc['id'] != location_id]
        save_locations(locations)

        return jsonify({'message': 'Location deleted successfully'}), 204
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def register_routes(app):
    app.register_blueprint(location_bp, url_prefix='/api')