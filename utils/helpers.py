import os
import json
import re
from typing import Any, Dict, List, Optional

class FileStorage:
    """Handles file storage for application data."""
    
    def __init__(self, filename: str):
        self.filename = filename
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Ensure the data file exists."""
        if not os.path.exists(self.filename):
            with open(self.filename, 'w') as f:
                json.dump({}, f)

    def load_data(self) -> Dict[str, Any]:
        """Load data from the JSON file."""
        with open(self.filename, 'r') as f:
            return json.load(f)

    def save_data(self, data: Dict[str, Any]):
        """Save data to the JSON file."""
        with open(self.filename, 'w') as f:
            json.dump(data, f, indent=4)

def validate_email(email: str) -> bool:
    """Validate the format of an email address."""
    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(email_regex, email) is not None

def validate_location(location: str) -> bool:
    """Validate the format of a location string."""
    return isinstance(location, str) and len(location) > 0

def validate_time_format(time_str: str) -> bool:
    """Validate the time format (HH:MM)."""
    time_regex = r'^(0[0-9]|1[0-9]|2[0-3]):[0-5][0-9]$'
    return re.match(time_regex, time_str) is not None

def format_ride_data(ride: Dict[str, Any]) -> Dict[str, Any]:
    """Format ride data for consistent presentation."""
    return {
        'departure': ride.get('departure'),
        'destination': ride.get('destination'),
        'time': ride.get('time'),
        'available_seats': ride.get('available_seats'),
        'driver': ride.get('driver'),
    }

def log_error(message: str):
    """Log error messages to a file."""
    log_file = 'error.log'
    with open(log_file, 'a') as f:
        f.write(f"{message}\n")

def handle_user_input(user_input: Dict[str, Any]) -> Optional[str]:
    """Handle user input and validate required fields."""
    if not validate_email(user_input.get('email', '')):
        return "Invalid email format."
    
    if not validate_location(user_input.get('location', '')):
        return "Location is required."
    
    if not validate_time_format(user_input.get('preferred_time', '')):
        return "Preferred time must be in HH:MM format."
    
    return None

def get_session_token(user_id: str) -> str:
    """Generate a session token for a user."""
    return f"token-{user_id}"

def save_user_data(user_data: Dict[str, Any], storage: FileStorage):
    """Save user data to the storage."""
    try:
        data = storage.load_data()
        data[user_data['id']] = user_data
        storage.save_data(data)
    except Exception as e:
        log_error(f"Failed to save user data: {str(e)}")