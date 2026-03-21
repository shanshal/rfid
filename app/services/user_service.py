from app.db.fake_db import fake_user_table
from app.models.user import User


def list_users() -> list[User]:
    return fake_user_table.list()


def create_user(name: str, email: str) -> User:
    existing = [user for user in fake_user_table.list() if user.email.lower() == email.lower()]
    if existing:
        raise ValueError("A user with this email already exists")

    return fake_user_table.create(name=name, email=email)
