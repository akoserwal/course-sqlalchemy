"""
Exercise 4: Factories and Reusable Fixtures

Goals:
- Create factory helper functions
- Reuse fixtures across tests (factory pattern)
"""

import pytest
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()


class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))


@pytest.fixture(scope="session")
def engine():
    return create_engine("sqlite:///:memory:")


@pytest.fixture()
def db(engine):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture()
def customer_factory(db: Session):
    def create_customer(name: str = "John Doe") -> Customer:
        c = Customer(name=name)
        db.add(c)
        db.commit()
        return c
    return create_customer


def test_customer_factory(customer_factory):
    c1 = customer_factory("Alice")
    c2 = customer_factory("Bob")
    assert c1.id != c2.id
