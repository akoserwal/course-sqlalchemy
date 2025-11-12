"""
Exercise 1: Async SQLAlchemy Basics

Goals:
- Use AsyncEngine and AsyncSession
- Run simple async queries
"""

import asyncio
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))


async def main():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with async_session() as session:
        session.add(User(name="Alice"))
        await session.commit()

    async with async_session() as session:
        res = await session.get(User, 1)
        print("Fetched:", res.name)


if __name__ == "__main__":
    asyncio.run(main())
