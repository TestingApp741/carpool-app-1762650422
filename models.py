from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    rides_offered = db.relationship('Ride', backref='driver', lazy=True)
    rides_requested = db.relationship('RideRequest', backref='passenger', lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

class Ride(db.Model):
    __tablename__ = 'rides'
    
    id = db.Column(db.Integer, primary_key=True)
    departure_location = db.Column(db.String(100), nullable=False)
    arrival_location = db.Column(db.String(100), nullable=False)
    departure_time = db.Column(db.DateTime, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    driver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    ride_requests = db.relationship('RideRequest', backref='ride', lazy=True)

    def __repr__(self) -> str:
        return f'<Ride {self.id} from {self.departure_location} to {self.arrival_location}>'

class RideRequest(db.Model):
    __tablename__ = 'ride_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    ride_id = db.Column(db.Integer, db.ForeignKey('rides.id'), nullable=False)
    passenger_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    request_time = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f'<RideRequest {self.id} for Ride {self.ride_id}>'

def init_db(app) -> None:
    with app.app_context():
        db.create_all()
        if not os.path.exists('data'):
            os.makedirs('data')
        if not os.path.isfile('data/users.json'):
            with open('data/users.json', 'w') as f:
                json.dump([], f)
        if not os.path.isfile('data/rides.json'):
            with open('data/rides.json', 'w') as f:
                json.dump([], f)
        if not os.path.isfile('data/ride_requests.json'):
            with open('data/ride_requests.json', 'w') as f:
                json.dump([], f)

def save_data_to_json() -> None:
    users = User.query.all()
    rides = Ride.query.all()
    ride_requests = RideRequest.query.all()

    with open('data/users.json', 'w') as f:
        json.dump([user.email for user in users], f)

    with open('data/rides.json', 'w') as f:
        json.dump([{'id': ride.id, 'departure_location': ride.departure_location, 'arrival_location': ride.arrival_location} for ride in rides], f)

    with open('data/ride_requests.json', 'w') as f:
        json.dump([{'id': request.id, 'ride_id': request.ride_id, 'passenger_id': request.passenger_id} for request in ride_requests], f)