"""
Exercise 2: Many-to-Many with Association Table

Goals:
- Model many-to-many (users <-> groups)
- Add/remove associations
- Query across relationships
"""

from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import declarative_base, relationship, Session

Base = declarative_base()

user_group = Table(
    "user_group",
    Base.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("group_id", ForeignKey("groups.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))

    groups = relationship("Group", secondary=user_group, back_populates="users")


class Group(Base):
    __tablename__ = "groups"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))

    users = relationship("User", secondary=user_group, back_populates="groups")


def demo_many_to_many():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        u1 = User(name="Alice")
        u2 = User(name="Bob")
        g1 = Group(name="Admins")
        g2 = Group(name="Editors")

        u1.groups.extend([g1, g2])
        u2.groups.append(g2)
        session.add_all([u1, u2])
        session.commit()

    with Session(engine) as session:
        alice = session.query(User).filter_by(name="Alice").one()
        print("Alice groups:", [g.name for g in alice.groups])
        editors = session.query(Group).filter_by(name="Editors").one()
        print("Editors users:", [u.name for u in editors.users])


if __name__ == "__main__":
    demo_many_to_many()
