"""
Exercise 3: Audit Logging via SQLAlchemy Events

Goals:
- Capture insert/update/delete events
- Record who/when/what changed (simplified)
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, event
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    entity = Column(String(50))
    action = Column(String(20))
    timestamp = Column(String(50))
    details = Column(String(200))


def log_action(session: Session, entity: str, action: str, details: str):
    session.add(AuditLog(entity=entity, action=action, timestamp=datetime.utcnow().isoformat(), details=details))


def attach_listeners():
    @event.listens_for(Session, "after_flush")
    def after_flush(session, context):
        for obj in session.new:
            log_action(session, obj.__class__.__name__, "INSERT", f"id={getattr(obj, 'id', None)}")
        for obj in session.dirty:
            if session.is_modified(obj):
                log_action(session, obj.__class__.__name__, "UPDATE", f"id={getattr(obj, 'id', None)}")
        for obj in session.deleted:
            log_action(session, obj.__class__.__name__, "DELETE", f"id={getattr(obj, 'id', None)}")


def demo_audit():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    attach_listeners()

    with Session(engine) as session:
        u = User(name="Alice")
        session.add(u)
        session.commit()

        u.name = "Alice Smith"
        session.commit()

        session.delete(u)
        session.commit()

    with Session(engine) as session:
        logs = session.query(AuditLog).all()
        for log in logs:
            print(f"{log.timestamp} {log.entity} {log.action} {log.details}")


if __name__ == "__main__":
    demo_audit()
