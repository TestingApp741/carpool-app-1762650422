from flask import Blueprint, request, jsonify
from models import db, Payment, User
from config import PAYMENT_GATEWAY_URL, PAYMENT_API_KEY
import requests
import os
import json

payments_bp = Blueprint('payments', __name__)

def log_error(message):
    with open('error_log.json', 'a') as f:
        json.dump({'error': message}, f)
        f.write('\n')

def process_payment(payment_data):
    try:
        response = requests.post(PAYMENT_GATEWAY_URL, json=payment_data, headers={'Authorization': f'Bearer {PAYMENT_API_KEY}'})
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        log_error(str(e))
        raise

@payments_bp.route('/api/payments', methods=['POST'])
def create_payment():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        amount = data.get('amount')
        payment_method = data.get('payment_method')

        if not all([user_id, amount, payment_method]):
            return jsonify({'error': 'Missing required fields'}), 400

        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        payment_data = {
            'amount': amount,
            'currency': 'USD',
            'payment_method': payment_method,
            'description': f'Payment for user {user_id}'
        }

        payment_response = process_payment(payment_data)

        new_payment = Payment(user_id=user_id, amount=amount, status=payment_response['status'])
        db.session.add(new_payment)
        db.session.commit()

        return jsonify({'message': 'Payment processed successfully', 'payment_id': new_payment.id}), 201

    except Exception as e:
        log_error(str(e))
        return jsonify({'error': 'An error occurred while processing your request.'}), 500

@payments_bp.route('/api/payments/<int:payment_id>', methods=['GET'])
def get_payment_status(payment_id):
    try:
        payment = Payment.query.get(payment_id)
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404

        return jsonify({'payment_id': payment.id, 'status': payment.status}), 200

    except Exception as e:
        log_error(str(e))
        return jsonify({'error': 'An error occurred while retrieving payment status.'}), 500

def register_routes(app):
    app.register_blueprint(payments_bp, url_prefix='/api') 

if not os.path.exists('error_log.json'):
    with open('error_log.json', 'w') as f:
        json.dump([], f)  # Initialize the error log file if it doesn't exist.