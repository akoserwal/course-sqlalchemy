"""
Exercise 2: Async SQLAlchemy with FastAPI

Goals:
- Provide AsyncSession via dependency
- Implement simple async CRUD endpoint
"""

from typing import AsyncGenerator
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))


class ItemIn(BaseModel):
    name: str


app = FastAPI()

engine = create_async_engine("sqlite+aiosqlite:///:memory:")
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.on_event("startup")
async def on_startup():
    await init_models()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session


@app.post("/items")
async def create_item(payload: ItemIn, session: AsyncSession = Depends(get_session)):
    item = Item(name=payload.name)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return {"id": item.id, "name": item.name}
