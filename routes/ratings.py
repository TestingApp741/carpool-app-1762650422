from flask import Blueprint, request, jsonify
from models import db, Rating, User, Ride
from sqlalchemy.exc import IntegrityError
import os
import json

ratings_bp = Blueprint('ratings', __name__)

@ratings_bp.route('/api/ratings', methods=['POST'])
def submit_rating():
    data = request.get_json()
    user_id = data.get('user_id')
    ride_id = data.get('ride_id')
    rating_value = data.get('rating_value')
    review = data.get('review', '')

    if not all([user_id, ride_id, rating_value]):
        return jsonify({'error': 'Missing required fields'}), 400

    if not isinstance(rating_value, int) or not (1 <= rating_value <= 5):
        return jsonify({'error': 'Rating value must be an integer between 1 and 5'}), 400

    try:
        new_rating = Rating(user_id=user_id, ride_id=ride_id, rating_value=rating_value, review=review)
        db.session.add(new_rating)
        db.session.commit()
        return jsonify({'message': 'Rating submitted successfully'}), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Rating already exists for this user and ride'}), 409
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@ratings_bp.route('/api/ratings/<int:ride_id>', methods=['GET'])
def get_ratings(ride_id):
    try:
        ratings = Rating.query.filter_by(ride_id=ride_id).all()
        return jsonify([{
            'user_id': rating.user_id,
            'rating_value': rating.rating_value,
            'review': rating.review
        } for rating in ratings]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def register_routes(app):
    app.register_blueprint(ratings_bp)