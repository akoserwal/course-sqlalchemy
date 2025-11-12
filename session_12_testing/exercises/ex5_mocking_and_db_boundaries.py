"""
Exercise 5: Mocking and DB Boundaries

Goals:
- Mock repository/service layer when unit testing business logic
- Avoid DB in pure unit tests
"""

from dataclasses import dataclass
from typing import Protocol, Optional


class UserRepo(Protocol):
    def get_by_id(self, user_id: int) -> Optional["UserModel"]:
        ...


@dataclass
class UserModel:
    id: int
    name: str


class UserService:
    def __init__(self, repo: UserRepo):
        self.repo = repo

    def greeting(self, user_id: int) -> str:
        user = self.repo.get_by_id(user_id)
        return f"Hello, {user.name}!" if user else "Hello, guest!"


def test_service_with_mock():
    class FakeRepo:
        def get_by_id(self, user_id: int) -> Optional[UserModel]:
            return UserModel(id=user_id, name="Alice")

    svc = UserService(FakeRepo())
    assert svc.greeting(1) == "Hello, Alice!"


def test_service_guest():
    class FakeRepo:
        def get_by_id(self, user_id: int) -> Optional[UserModel]:
            return None

    svc = UserService(FakeRepo())
    assert svc.greeting(2) == "Hello, guest!"
