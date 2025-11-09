from flask import Blueprint, request, jsonify
from models import Ride, User
from rides import search_rides
import logging

search_bp = Blueprint('search', __name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@search_bp.route('/api/search', methods=['GET'])
def search():
    try:
        location = request.args.get('location')
        destination = request.args.get('destination')
        preferred_time = request.args.get('preferred_time')

        if not location or not destination or not preferred_time:
            logger.warning("Missing search parameters.")
            return jsonify({'error': 'Location, destination, and preferred time are required.'}), 400

        user_id = request.headers.get('User-ID')
        if not user_id:
            logger.warning("User-ID header is missing.")
            return jsonify({'error': 'User-ID header is required.'}), 401

        rides = search_rides(location, destination, preferred_time, user_id)

        if not rides:
            logger.info("No rides found for the given criteria.")
            return jsonify({'message': 'No rides found.'}), 404

        return jsonify({'rides': [ride.to_dict() for ride in rides]}), 200

    except Exception as e:
        logger.error(f"Error occurred during search: {str(e)}")
        return jsonify({'error': 'An error occurred while processing your request.'}), 500

def register_routes(app):
    app.register_blueprint(search_bp)