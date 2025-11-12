"""
Exercise 1: Unit Testing Models

Goals:
- Validate constraints and defaults
- Test simple pure-Python logic on models
"""

import pytest
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(50))

    def display_name(self) -> str:
        return self.name.upper()


@pytest.fixture()
def engine():
    return create_engine("sqlite:///:memory:")


@pytest.fixture()
def db(engine):
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_display_name():
    u = User(name="alice")
    assert u.display_name() == "ALICE"


def test_insert_and_read(db: Session):
    u = User(name="Bob")
    db.add(u)
    db.commit()
    fetched = db.get(User, u.id)
    assert fetched.name == "Bob"
