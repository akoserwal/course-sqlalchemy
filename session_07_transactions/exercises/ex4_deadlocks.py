"""
Exercise 4: Deadlocks - Reproduce and Resolve

Goals:
- Reproduce a classic deadlock with two accounts
- Detect deadlock errors
- Fix by consistent lock ordering
"""

import threading
import time
from sqlalchemy import create_engine, Column, Integer, String, Float, select
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.exc import OperationalError

Base = declarative_base()


class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    balance = Column(Float)


def transfer_without_order(engine, from_id, to_id, amount):
    with Session(engine) as session:
        a = session.execute(select(Account).where(Account.id == from_id).with_for_update()).scalar_one()
        time.sleep(0.2)
        b = session.execute(select(Account).where(Account.id == to_id).with_for_update()).scalar_one()
        a.balance -= amount
        b.balance += amount
        session.commit()


def transfer_with_order(engine, from_id, to_id, amount):
    with Session(engine) as session:
        first, second = sorted([from_id, to_id])
        first_acc = session.execute(select(Account).where(Account.id == first).with_for_update()).scalar_one()
        second_acc = session.execute(select(Account).where(Account.id == second).with_for_update()).scalar_one()
        if first_acc.id == from_id:
            src, dst = first_acc, second_acc
        else:
            src, dst = second_acc, first_acc
        src.balance -= amount
        dst.balance += amount
        session.commit()


def demo_deadlock_and_fix():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        session.add_all([Account(id=1, name="A1", balance=1000), Account(id=2, name="A2", balance=1000)])
        session.commit()

    print("Reproducing deadlock (may vary by DB)")
    t1 = threading.Thread(target=lambda: _safe_run(transfer_without_order, engine, 1, 2, 100))
    t2 = threading.Thread(target=lambda: _safe_run(transfer_without_order, engine, 2, 1, 50))
    t1.start(); t2.start(); t1.join(); t2.join()

    print("\nApplying consistent ordering (deadlock-free)")
    t3 = threading.Thread(target=lambda: transfer_with_order(engine, 1, 2, 100))
    t4 = threading.Thread(target=lambda: transfer_with_order(engine, 2, 1, 50))
    t3.start(); t4.start(); t3.join(); t4.join()
    print("Done without deadlocks")


def _safe_run(fn, *args):
    try:
        fn(*args)
    except OperationalError as e:
        print("Detected deadlock/lock error:", str(e)[:120])


if __name__ == "__main__":
    demo_deadlock_and_fix()
