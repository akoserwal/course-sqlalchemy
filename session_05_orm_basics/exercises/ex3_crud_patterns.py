"""
Exercise 3: CRUD Patterns and Flush/Commit Semantics

Goals:
- Create/Read/Update/Delete patterns with SQLAlchemy ORM
- Understand when write happens (flush vs commit)
- Show returning values and bulk operations tradeoffs
"""

from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))


def run_crud_demo():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    # CREATE
    with Session(engine) as session:
        p = Product(name="Widget")
        session.add(p)
        session.flush()  # assign id now
        print(f"Created Product id={p.id}")
        session.commit()

    # READ
    with Session(engine) as session:
        found = session.get(Product, 1)
        print(f"Read: {found}")

    # UPDATE
    with Session(engine) as session:
        p = session.get(Product, 1)
        p.name = "Widget Pro"
        session.commit()  # flush + commit
        print("Updated name -> Widget Pro")

    # DELETE
    with Session(engine) as session:
        p = session.get(Product, 1)
        session.delete(p)
        session.commit()
        print("Deleted product")


if __name__ == "__main__":
    run_crud_demo()
