"""
Exercise 1: Understanding Object-Relational Impedance Mismatch

Learn to identify and solve common impedance mismatch problems:
- Inheritance mapping
- Collection types
- Identity vs equality
- Granularity mismatch
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, Table
from sqlalchemy.orm import declarative_base, relationship, Session
from datetime import datetime

Base = declarative_base()


# PROBLEM 1: Inheritance Mapping
# How do you map an inheritance hierarchy to tables?

class Vehicle:
    """Base class for all vehicles"""
    def __init__(self, make, model, year):
        self.make = make
        self.model = model
        self.year = year


class Car(Vehicle):
    """Car with specific attributes"""
    def __init__(self, make, model, year, num_doors):
        super().__init__(make, model, year)
        self.num_doors = num_doors


class Motorcycle(Vehicle):
    """Motorcycle with specific attributes"""
    def __init__(self, make, model, year, engine_cc):
        super().__init__(make, model, year)
        self.engine_cc = engine_cc


# TODO: Map the Vehicle hierarchy using SQLAlchemy
# Try THREE different strategies:
# 1. Single Table Inheritance (one table for all)
# 2. Joined Table Inheritance (one table per class)
# 3. Concrete Table Inheritance (separate tables, no joins)

# Strategy 1: Single Table Inheritance
class VehicleSingleTable(Base):
    __tablename__ = 'vehicles_single'
    
    # TODO: Define columns
    # Hint: Use a 'type' discriminator column
    pass


# Strategy 2: Joined Table Inheritance
class VehicleJoined(Base):
    __tablename__ = 'vehicles_joined'
    
    # TODO: Define base columns
    pass


class CarJoined(VehicleJoined):
    __tablename__ = 'cars_joined'
    
    # TODO: Define car-specific columns
    # Hint: Use ForeignKey to vehicles_joined
    pass


# PROBLEM 2: Collection Mapping
# Python has lists/sets, databases have tables. How do you map them?

class Author(Base):
    __tablename__ = 'authors'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    # TODO: Map books as a Python list
    # Hint: Use relationship()
    # books = ?


class Book(Base):
    __tablename__ = 'books'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    author_id = Column(Integer, ForeignKey('authors.id'))
    
    # TODO: Add relationship back to author


# PROBLEM 3: Identity vs Equality
# Python: a == b (equality), a is b (identity)
# Database: Primary keys for identity, but sessions complicate this!

def demonstrate_identity_issue():
    """
    Show how the same database row can have different Python identities
    """
    engine = create_engine('sqlite:///:memory:', echo=True)
    Base.metadata.create_all(engine)
    
    # Create an author
    with Session(engine) as session:
        author = Author(name="John Doe")
        session.add(author)
        session.commit()
        author_id = author.id
    
    # TODO: Fetch the same author in TWO different sessions
    # Compare identity (is) vs equality (==)
    
    with Session(engine) as session1:
        author1 = None  # TODO: Query author
        
    with Session(engine) as session2:
        author2 = None  # TODO: Query author
    
    # TODO: Test identity and equality
    # print(f"Same database row: {author1.id == author2.id}")
    # print(f"Same Python object: {author1 is author2}")
    # print(f"Equal: {author1 == author2}")


# PROBLEM 4: Granularity Mismatch
# Sometimes you want a Python class without a dedicated table

class Address:
    """Value object - no independent identity"""
    def __init__(self, street, city, zip_code):
        self.street = street
        self.city = city
        self.zip_code = zip_code


class Customer(Base):
    __tablename__ = 'customers'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    # Option 1: Flatten address into customer table
    address_street = Column(String(200))
    address_city = Column(String(100))
    address_zip = Column(String(20))
    
    # TODO: How would you make this cleaner?
    # Hint: Look up composite types or JSON columns


# PROBLEM 5: Navigation Differences
# OOP: Follow references (author.books)
# SQL: JOIN tables

def demonstrate_navigation():
    """
    Show the difference between OOP navigation and SQL JOINs
    """
    engine = create_engine('sqlite:///:memory:', echo=True)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # Create test data
        author = Author(name="Jane Smith")
        book1 = Book(title="Book 1", author=author)
        book2 = Book(title="Book 2", author=author)
        
        session.add_all([author, book1, book2])
        session.commit()
        
        # OOP way: Navigate relationships
        # TODO: Get author and print their books
        # author = session.get(Author, 1)
        # for book in author.books:
        #     print(book.title)
        
        # SQL way: Explicit JOIN
        # TODO: Write a query with explicit join
        # from sqlalchemy import select
        # stmt = select(...).join(...)


# ============================================================================
# EXERCISES
# ============================================================================

def exercise_1_single_table_inheritance():
    """
    Implement Single Table Inheritance for vehicles
    
    Tasks:
    1. Complete VehicleSingleTable with discriminator
    2. Create Car and Motorcycle subclasses
    3. Insert different vehicle types
    4. Query only cars
    5. Query only motorcycles
    """
    print("\n=== Exercise 1: Single Table Inheritance ===")
    # TODO: Implement
    pass


def exercise_2_collection_types():
    """
    Experiment with different collection types
    
    Tasks:
    1. Complete Author-Book relationships
    2. Try relationship(collection_class=set)
    3. Try relationship(collection_class=list)
    4. Add ordering with order_by
    5. Demonstrate lazy vs eager loading
    """
    print("\n=== Exercise 2: Collection Types ===")
    # TODO: Implement
    pass


def exercise_3_identity_management():
    """
    Explore identity map and object identity
    
    Tasks:
    1. Demonstrate identity map within a session
    2. Show that same query returns same object (in session)
    3. Show that different sessions have different objects
    4. Implement __eq__ and __hash__ for proper equality
    """
    print("\n=== Exercise 3: Identity Management ===")
    # TODO: Implement
    demonstrate_identity_issue()


def exercise_4_composite_types():
    """
    Handle composite types (Address) elegantly
    
    Tasks:
    1. Use composite() for Address
    2. Create customers with addresses
    3. Query by address fields
    4. Alternative: Use JSON column for address
    """
    print("\n=== Exercise 4: Composite Types ===")
    # TODO: Implement
    pass


def exercise_5_navigation_patterns():
    """
    Compare OOP navigation vs SQL joins
    
    Tasks:
    1. Navigate relationships (author.books)
    2. Perform explicit joins
    3. Measure performance differences
    4. Identify N+1 query problems
    """
    print("\n=== Exercise 5: Navigation Patterns ===")
    # TODO: Implement
    demonstrate_navigation()


# ============================================================================
# REFLECTION QUESTIONS
# ============================================================================

REFLECTION_QUESTIONS = """
1. When would you use Single Table Inheritance vs Joined Table Inheritance?
   Hint: Consider query complexity vs storage efficiency

2. Why does the ORM need an "identity map"?
   Hint: What would happen without it?

3. When should you use composite types vs separate tables?
   Hint: Think about whether the component has independent identity

4. What are the performance implications of relationship navigation?
   Hint: How many queries are executed?

5. How does SQLAlchemy bridge the impedance mismatch?
   Hint: List specific features that solve specific problems

6. When would you NOT want to use an ORM?
   Hint: What problems does an ORM NOT solve well?
"""


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 1: Object-Relational Impedance Mismatch")
    print("=" * 60)
    
    exercise_1_single_table_inheritance()
    exercise_2_collection_types()
    exercise_3_identity_management()
    exercise_4_composite_types()
    exercise_5_navigation_patterns()
    
    print("\n" + "=" * 60)
    print("REFLECTION QUESTIONS")
    print("=" * 60)
    print(REFLECTION_QUESTIONS)
    
    print("\n💡 Key Takeaways:")
    print("   • OOP and relational models are fundamentally different")
    print("   • ORMs bridge the gap but don't eliminate it")
    print("   • Understanding the mismatch helps you use ORMs effectively")
    print("   • Sometimes raw SQL is the better choice")

