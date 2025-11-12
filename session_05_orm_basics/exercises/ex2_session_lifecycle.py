"""
Exercise 2: Session Lifecycle and Object States

Goals:
- Understand Transient, Pending, Persistent, Deleted, Detached
- Learn flush vs commit, expire vs refresh
- Practice unit of work patterns
"""

from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))


def demo_session_states():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        # Transient (not in session, no identity)
        u = User(name="Alice")
        print(f"Transient? id={u.id}")

        # Pending (added to session, not flushed)
        session.add(u)
        print("Added to session (pending)")

        # Flush assigns identity (Persistent)
        session.flush()
        print(f"Flushed -> id={u.id} (persistent)")

        # Expire clears attributes (will be reloaded on access)
        session.expire(u)
        print("Expired user; next attribute access triggers reload")
        _ = u.name

        # Refresh forces reload immediately
        session.refresh(u)
        print("Refreshed user from DB")

        # Delete marks as deleted until flush/commit
        session.delete(u)
        print("Marked for delete (deleted state)")
        session.commit()
        print("Committed delete")

    # Detached after session closes
    print("Session closed; objects are detached")


if __name__ == "__main__":
    demo_session_states()
