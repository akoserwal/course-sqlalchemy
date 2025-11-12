"""
Exercise 3: Bulk Operations and Batching

Goals:
- Compare add_all vs bulk_save_objects vs core executemany
- Show batching benefits for large inserts
"""

import time
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()


class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    name = Column(String(50))


def insert_strategy(session: Session, n: int, strategy: str):
    data = [Event(name=f"e{i}") for i in range(n)]
    start = time.time()
    if strategy == "add_all":
        session.add_all(data)
        session.commit()
    elif strategy == "bulk_save_objects":
        session.bulk_save_objects(data)
        session.commit()
    elif strategy == "core":
        session.execute(Event.__table__.insert(), [{"name": f"e{i}"} for i in range(n)])
        session.commit()
    return time.time() - start


def run_bulk_demo():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        for strategy in ["add_all", "bulk_save_objects", "core"]:
            t = insert_strategy(session, 500, strategy)
            print(f"{strategy:18s} -> {t:.4f}s")


if __name__ == "__main__":
    run_bulk_demo()
