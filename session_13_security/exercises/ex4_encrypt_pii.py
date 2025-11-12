"""
Exercise 4: Encrypting PII at Rest (Application-level)

Goals:
- Encrypt sensitive fields before write
- Decrypt on read (transparent accessors)
"""

from sqlalchemy import create_engine, Column, Integer, LargeBinary
from sqlalchemy.orm import declarative_base, Session

# For demo purposes only; use a proper key mgmt system in production
from cryptography.fernet import Fernet

Base = declarative_base()


class Secret(Base):
    __tablename__ = "secrets"
    id = Column(Integer, primary_key=True)
    _ssn = Column("ssn", LargeBinary)

    def set_ssn(self, ssn: str, key: bytes):
        f = Fernet(key)
        self._ssn = f.encrypt(ssn.encode())

    def get_ssn(self, key: bytes) -> str:
        f = Fernet(key)
        return f.decrypt(self._ssn).decode()


def demo_encryption():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    key = Fernet.generate_key()

    with Session(engine) as session:
        s = Secret()
        s.set_ssn("123-45-6789", key)
        session.add(s)
        session.commit()

    with Session(engine) as session:
        s2 = session.get(Secret, 1)
        print("Decrypted SSN:", s2.get_ssn(key))


if __name__ == "__main__":
    demo_encryption()
