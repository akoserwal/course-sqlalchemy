import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


@pytest.fixture(scope="session")
def engine():
    # Shared engine for faster tests; override in tests if needed
    return create_engine("sqlite:///:memory:")


@pytest.fixture()
def db(engine):
    # Return a simple session fixture; tests may manage metadata
    with Session(engine) as session:
        yield session
