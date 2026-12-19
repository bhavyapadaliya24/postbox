# display users data

from app import app
from models import User


def display_users():
    """Print all registered users within the Flask application context."""
    with app.app_context():
        users = User.query.all()
        if not users:
            print("No users found.")
            return
        for user in users:
            print(f"ID: {user.id}, Name: {user.name}, Email: {user.email}")


if __name__ == "__main__":
    display_users()
