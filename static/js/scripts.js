document.addEventListener('DOMContentLoaded', () => {
    const rideSearchForm = document.getElementById('rideSearchForm');
    const rideResultsContainer = document.getElementById('rideResults');
    const messageContainer = document.getElementById('messageContainer');
    const notificationContainer = document.getElementById('notificationContainer');

    const showMessage = (message, type = 'info') => {
        const messageElement = document.createElement('div');
        messageElement.className = `message ${type}`;
        messageElement.textContent = message;
        messageContainer.appendChild(messageElement);
        setTimeout(() => {
            messageContainer.removeChild(messageElement);
        }, 3000);
    };

    const fetchRides = async (event) => {
        event.preventDefault();
        const formData = new FormData(rideSearchForm);
        const searchParams = new URLSearchParams(formData).toString();

        try {
            const response = await fetch(`/api/rides/search?${searchParams}`);
            if (!response.ok) throw new Error('Failed to fetch rides');
            const rides = await response.json();
            displayRides(rides);
        } catch (error) {
            showMessage(error.message, 'error');
        }
    };

    const displayRides = (rides) => {
        rideResultsContainer.innerHTML = '';
        if (rides.length === 0) {
            rideResultsContainer.innerHTML = '<p>No rides found.</p>';
            return;
        }

        rides.forEach(ride => {
            const rideElement = document.createElement('div');
            rideElement.className = 'ride-card';
            rideElement.innerHTML = `
                <h3>${ride.title}</h3>
                <p>From: ${ride.startLocation} To: ${ride.endLocation}</p>
                <p>Time: ${new Date(ride.time).toLocaleString()}</p>
                <button class="btn book-ride" data-id="${ride.id}">Book Ride</button>
            `;
            rideResultsContainer.appendChild(rideElement);
        });

        attachBookRideListeners();
    };

    const attachBookRideListeners = () => {
        const bookButtons = document.querySelectorAll('.book-ride');
        bookButtons.forEach(button => {
            button.addEventListener('click', async (event) => {
                const rideId = event.target.dataset.id;
                try {
                    const response = await fetch(`/api/rides/book/${rideId}`, { method: 'POST' });
                    if (!response.ok) throw new Error('Failed to book ride');
                    showMessage('Ride booked successfully!', 'success');
                    fetchNotifications();
                } catch (error) {
                    showMessage(error.message, 'error');
                }
            });
        });
    };

    const fetchNotifications = async () => {
        try {
            const response = await fetch('/api/notifications');
            if (!response.ok) throw new Error('Failed to fetch notifications');
            const notifications = await response.json();
            displayNotifications(notifications);
        } catch (error) {
            showMessage(error.message, 'error');
        }
    };

    const displayNotifications = (notifications) => {
        notificationContainer.innerHTML = '';
        notifications.forEach(notification => {
            const notificationElement = document.createElement('div');
            notificationElement.className = 'notification';
            notificationElement.textContent = notification.message;
            notificationContainer.appendChild(notificationElement);
        });
    };

    rideSearchForm.addEventListener('submit', fetchRides);
    fetchNotifications();
}); 

// CSS styles for a polished UI
const style = document.createElement('style');
style.textContent = `
    body {
        font-family: 'Arial', sans-serif;
        background-color: #f9f9f9;
        color: #333;
        margin: 0;
        padding: 20px;
    }
    .container {
        max-width: 800px;
        margin: auto;
        padding: 20px;
        background: white;
        border-radius: 8px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }
    h1, h3 {
        color: #2c3e50;
    }
    .ride-card {
        border: 1px solid #e1e1e1;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
        transition: box-shadow 0.3s;
    }
    .ride-card:hover {
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
    }
    .btn {
        background-color: #3498db;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 10px 15px;
        cursor: pointer;
        transition: background-color 0.3s;
    }
    .btn:hover {
        background-color: #2980b9;
    }
    .message {
        padding: 10px;
        margin: 10px 0;
        border-radius: 5px;
        display: inline-block;
    }
    .message.info {
        background-color: #d9edf7;
        color: #31708f;
    }
    .message.success {
        background-color: #dff0d8;
        color: #3c763d;
    }
    .message.error {
        background-color: #f2dede;
        color: #a94442;
    }
    .notification {
        background-color: #f0f8ff;
        border-left: 5px solid #3498db;
        padding: 10px;
        margin: 5px 0;
        border-radius: 5px;
    }
`;
document.head.appendChild(style);