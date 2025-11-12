"""
Exercise 1: Table Definition and Creation
Duration: 20 minutes
Difficulty: Easy-Medium

OBJECTIVE:
Learn to define tables using SQLAlchemy Core's Table construct and
create them in a database.

TASKS:
1. Define tables for a library system
2. Add proper constraints
3. Create foreign key relationships
4. Add indexes
5. Create the tables in a database
"""

from sqlalchemy import (
    create_engine, MetaData, Table, Column,
    Integer, String, Text, Date, Float, Boolean,
    ForeignKey, CheckConstraint, UniqueConstraint, Index
)

# Create engine and metadata
engine = create_engine('sqlite:///library.db', echo=True)
metadata = MetaData()


def task1_define_basic_tables():
    """
    Task 1: Define basic tables
    
    Create tables for:
    - authors (id, name, birth_year, country)
    - books (id, title, isbn, publication_year, pages)
    """
    # TODO: Define authors table
    authors = Table(
        'authors',
        metadata,
        # TODO: Add columns
        # - id: Integer, primary key
        # - name: String(100), not null
        # - birth_year: Integer
        # - country: String(50)
    )
    
    # TODO: Define books table
    books = Table(
        'books',
        metadata,
        # TODO: Add columns
        # - id: Integer, primary key
        # - title: String(200), not null
        # - isbn: String(13), unique
        # - publication_year: Integer
        # - pages: Integer
    )
    
    return authors, books


def task2_add_constraints():
    """
    Task 2: Add constraints to tables
    
    Add:
    - Check constraint: birth_year > 1000 and < 2024
    - Check constraint: pages > 0
    - Check constraint: publication_year > 1450 (after printing press)
    """
    authors = Table(
        'authors',
        metadata,
        Column('id', Integer, primary_key=True),
        Column('name', String(100), nullable=False),
        Column('birth_year', Integer),
        Column('country', String(50)),
        
        # TODO: Add check constraint for birth_year
        # Hint: CheckConstraint('birth_year > 1000 AND birth_year < 2024', name='valid_birth_year')
    )
    
    books = Table(
        'books',
        metadata,
        Column('id', Integer, primary_key=True),
        Column('title', String(200), nullable=False),
        Column('isbn', String(13), unique=True),
        Column('publication_year', Integer),
        Column('pages', Integer),
        
        # TODO: Add check constraints
    )
    
    return authors, books


def task3_add_relationships():
    """
    Task 3: Add foreign key relationships
    
    Create additional tables:
    - book_authors (many-to-many: books <-> authors)
    - genres (id, name)
    - book_genres (many-to-many: books <-> genres)
    """
    authors = Table(
        'authors',
        metadata,
        Column('id', Integer, primary_key=True),
        Column('name', String(100), nullable=False),
        Column('birth_year', Integer),
        Column('country', String(50)),
        CheckConstraint('birth_year > 1000 AND birth_year < 2024')
    )
    
    books = Table(
        'books',
        metadata,
        Column('id', Integer, primary_key=True),
        Column('title', String(200), nullable=False),
        Column('isbn', String(13), unique=True),
        Column('publication_year', Integer),
        Column('pages', Integer),
        CheckConstraint('pages > 0'),
        CheckConstraint('publication_year > 1450')
    )
    
    # TODO: Define genres table
    genres = Table(
        'genres',
        metadata,
        # TODO: Add columns
        # - id: Integer, primary key
        # - name: String(50), not null, unique
    )
    
    # TODO: Define book_authors junction table
    book_authors = Table(
        'book_authors',
        metadata,
        # TODO: Add columns
        # - book_id: Integer, ForeignKey('books.id')
        # - author_id: Integer, ForeignKey('authors.id')
        # Add primary key on both columns
    )
    
    # TODO: Define book_genres junction table
    book_genres = Table(
        'book_genres',
        metadata,
        # TODO: Similar to book_authors
    )
    
    return authors, books, genres, book_authors, book_genres


def task4_add_indexes():
    """
    Task 4: Add indexes for better query performance
    
    Add indexes on:
    - books.title (for search)
    - books.isbn (already unique, but explicit index)
    - authors.name (for search)
    - Composite index on (book_id, author_id) in book_authors
    """
    authors = Table(
        'authors',
        metadata,
        Column('id', Integer, primary_key=True),
        Column('name', String(100), nullable=False),
        Column('birth_year', Integer),
        Column('country', String(50))
    )
    
    books = Table(
        'books',
        metadata,
        Column('id', Integer, primary_key=True),
        Column('title', String(200), nullable=False),
        Column('isbn', String(13), unique=True),
        Column('publication_year', Integer),
        Column('pages', Integer)
    )
    
    # TODO: Add indexes
    # Hint: Index('idx_books_title', books.c.title)
    
    book_authors = Table(
        'book_authors',
        metadata,
        Column('book_id', Integer, ForeignKey('books.id'), primary_key=True),
        Column('author_id', Integer, ForeignKey('authors.id'), primary_key=True)
    )
    
    # TODO: Add composite index on book_authors
    
    return authors, books, book_authors


def task5_create_complete_schema():
    """
    Task 5: Create the complete library schema
    
    Combine everything: tables, constraints, relationships, indexes
    Then create the tables in the database.
    """
    # Clear metadata
    metadata.clear()
    
    # TODO: Define all tables with all features
    authors = Table(
        'authors',
        metadata,
        Column('id', Integer, primary_key=True),
        Column('name', String(100), nullable=False),
        Column('birth_year', Integer),
        Column('country', String(50)),
        CheckConstraint('birth_year > 1000 AND birth_year < 2024', name='valid_birth_year')
    )
    
    # TODO: Complete the rest of the tables
    
    # Create all tables
    print("\n" + "=" * 60)
    print("Creating tables...")
    print("=" * 60)
    
    metadata.create_all(engine)
    
    print("\n✅ Tables created successfully!")
    print("\nCreated tables:")
    for table_name in metadata.tables.keys():
        print(f"  - {table_name}")


def bonus_task_reflect_schema():
    """
    Bonus: Reflect an existing database schema
    
    Load table definitions from an existing database.
    """
    # TODO: Create a new MetaData and reflect from database
    # reflected_metadata = MetaData()
    # reflected_metadata.reflect(bind=engine)
    
    # TODO: Print information about reflected tables
    # for table_name, table in reflected_metadata.tables.items():
    #     print(f"\nTable: {table_name}")
    #     for column in table.columns:
    #         print(f"  - {column.name}: {column.type}")
    
    pass


def main():
    print("=" * 60)
    print("Exercise 1: Table Definition and Creation")
    print("=" * 60)
    
    # Uncomment tasks as you complete them:
    # task1_define_basic_tables()
    # task2_add_constraints()
    # task3_add_relationships()
    # task4_add_indexes()
    task5_create_complete_schema()
    # bonus_task_reflect_schema()


if __name__ == "__main__":
    main()


# REFLECTION QUESTIONS:
#
# Q1: Why is it important to add constraints at the database level?
# A:
#
# Q2: When would you use a composite index?
# A:
#
# Q3: What's the difference between unique=True on a Column vs UniqueConstraint?
# A:
#
# Q4: Why use junction tables for many-to-many relationships?
# A:

