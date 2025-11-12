"""
Exercise 2: Integration Testing with Temporary DB

Goals:
- Use an ephemeral database per test module
- Test simple read/write flows
"""

import pytest
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))


@pytest.fixture(scope="module")
def engine():
    return create_engine("sqlite:///:memory:")


@pytest.fixture(scope="module")
def db(engine):
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_create_and_read(db: Session):
    p = Product(name="Widget")
    db.add(p)
    db.commit()

    found = db.get(Product, p.id)
    assert found is not None
    assert found.name == "Widget"
