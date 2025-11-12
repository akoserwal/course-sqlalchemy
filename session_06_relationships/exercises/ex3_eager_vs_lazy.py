"""
Exercise 3: Eager vs Lazy Loading

Goals:
- See N+1 problem with lazy loading
- Apply selectinload/joinedload to fix
"""

from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, Session, selectinload, joinedload

Base = declarative_base()


class Author(Base):
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    books = relationship("Book", back_populates="author")


class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    author_id = Column(Integer, ForeignKey("authors.id"))
    author = relationship("Author", back_populates="books")


def seed(session: Session):
    authors = [Author(name=f"Author {i}") for i in range(5)]
    for a in authors:
        for j in range(5):
            a.books.append(Book(title=f"Book {a.name}-{j}"))
    session.add_all(authors)


def demo_loading():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        seed(session)
        session.commit()

    # Lazy loading (N+1)
    with Session(engine) as session:
        authors = session.query(Author).all()
        total_books = 0
        for a in authors:
            total_books += len(a.books)  # triggers per-author query
        print("Lazy total books:", total_books)

    # selectinload
    with Session(engine) as session:
        authors = session.query(Author).options(selectinload(Author.books)).all()
        total_books = sum(len(a.books) for a in authors)
        print("selectinload total books:", total_books)

    # joinedload
    with Session(engine) as session:
        authors = session.query(Author).options(joinedload(Author.books)).all()
        total_books = sum(len(a.books) for a in authors)
        print("joinedload total books:", total_books)


if __name__ == "__main__":
    demo_loading()
