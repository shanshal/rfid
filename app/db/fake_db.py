from threading import Lock

from app.models.user import User


class FakeUserTable:
    def __init__(self) -> None:
        self._users: list[User] = []
        self._next_id = 1
        self._lock = Lock()

    def list(self) -> list[User]:
        return list(self._users)

    def create(self, name: str, email: str) -> User:
        with self._lock:
            user = User(id=self._next_id, name=name, email=email)
            self._users.append(user)
            self._next_id += 1
            return user


fake_user_table = FakeUserTable()
