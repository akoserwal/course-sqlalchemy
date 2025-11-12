"""
Exercise 3: Transactional Tests (Rollback Between Tests)

Goals:
- Wrap tests in transactions
- Roll back after each test for isolation
"""

import pytest
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()


class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))


@pytest.fixture(scope="session")
def engine():
    return create_engine("sqlite:///:memory:")


@pytest.fixture()
def db(engine):
    # Create schema once
    Base.metadata.create_all(engine)
    # Begin a transaction
    connection = engine.connect()
    trans = connection.begin()
    session = Session(bind=connection)
    try:
        yield session
    finally:
        session.close()
        trans.rollback()
        connection.close()


def test_isolation_1(db: Session):
    db.add(Item(name="A"))
    db.commit()
    assert db.query(Item).count() == 1


def test_isolation_2(db: Session):
    # Should not see data from previous test
    assert db.query(Item).count() == 0
