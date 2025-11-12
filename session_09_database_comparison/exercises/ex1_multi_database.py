"""
Exercise 1: Multi-Database Setup
Duration: 25 minutes
Difficulty: Medium

OBJECTIVE:
Learn to use the same SQLAlchemy code with different databases.
Understand database portability and limitations.

SCENARIO:
You'll create the same application that works with SQLite (development),
MySQL (staging), and PostgreSQL (production) using identical code.
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, text
from sqlalchemy.orm import declarative_base, relationship, Session
from datetime import datetime

Base = declarative_base()

# Define models (work with ALL SQL databases!)
class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


def task1_sqlite_setup():
    """
    Task 1: Set up with SQLite (file-based, no installation needed)
    """
    print("\n" + "=" * 60)
    print("Task 1: SQLite Setup")
    print("=" * 60)
    
    # TODO: Create SQLite engine
    engine = create_engine('sqlite:///multi_db_demo.db', echo=True)
    
    # Create tables
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    # TODO: Insert test data
    with Session(engine) as session:
        products = [
            Product(name='Laptop', price=999.99, stock=10),
            Product(name='Mouse', price=25.50, stock=50),
            Product(name='Keyboard', price=75.00, stock=30),
        ]
        session.add_all(products)
        session.commit()
        
        # Query back
        count = session.query(Product).count()
        print(f"✅ SQLite: Created {count} products")


def task2_postgresql_setup():
    """
    Task 2: Set up with PostgreSQL (requires PostgreSQL installed)
    
    Installation:
    - macOS: brew install postgresql
    - Ubuntu: sudo apt-get install postgresql
    - Or use Docker: docker run -p 5432:5432 -e POSTGRES_PASSWORD=password postgres
    """
    print("\n" + "=" * 60)
    print("Task 2: PostgreSQL Setup")
    print("=" * 60)
    
    # TODO: Create PostgreSQL engine
    # Note: Update credentials as needed
    try:
        engine = create_engine(
            'postgresql://postgres:password@localhost:5432/test_db',
            echo=False
        )
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.scalar()
            print(f"✅ Connected to PostgreSQL: {version[:50]}...")
        
        # Create tables (same code as SQLite!)
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        
        # Insert data (same code!)
        with Session(engine) as session:
            products = [
                Product(name='Laptop Pro', price=1999.99, stock=5),
                Product(name='Mouse Pro', price=45.50, stock=25),
            ]
            session.add_all(products)
            session.commit()
            
            count = session.query(Product).count()
            print(f"✅ PostgreSQL: Created {count} products")
            
    except Exception as e:
        print(f"⚠️  PostgreSQL not available: {e}")
        print("   Install PostgreSQL or use Docker to try this")


def task3_mysql_setup():
    """
    Task 3: Set up with MySQL (requires MySQL installed)
    
    Installation:
    - macOS: brew install mysql
    - Ubuntu: sudo apt-get install mysql-server
    - Or use Docker: docker run -p 3306:3306 -e MYSQL_ROOT_PASSWORD=password mysql
    """
    print("\n" + "=" * 60)
    print("Task 3: MySQL Setup")
    print("=" * 60)
    
    # TODO: Create MySQL engine
    try:
        engine = create_engine(
            'mysql+pymysql://root:password@localhost:3306/test_db',
            echo=False
        )
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.scalar()
            print(f"✅ Connected to MySQL: {version}")
        
        # Create tables (same code!)
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        
        # Insert data (same code!)
        with Session(engine) as session:
            products = [
                Product(name='Laptop MySQL', price=1499.99, stock=8),
            ]
            session.add_all(products)
            session.commit()
            
            count = session.query(Product).count()
            print(f"✅ MySQL: Created {count} products")
            
    except Exception as e:
        print(f"⚠️  MySQL not available: {e}")
        print("   Install MySQL or use Docker to try this")


def task4_database_agnostic_code():
    """
    Task 4: Write code that works with any database
    
    The beauty of SQLAlchemy: write once, run anywhere!
    """
    print("\n" + "=" * 60)
    print("Task 4: Database-Agnostic Code")
    print("=" * 60)
    
    # TODO: Function that works with any database
    def get_expensive_products(engine, min_price=100):
        """This function works with SQLite, PostgreSQL, MySQL, etc."""
        with Session(engine) as session:
            products = session.query(Product)\
                .filter(Product.price >= min_price)\
                .order_by(Product.price.desc())\
                .all()
            return products
    
    # Test with SQLite
    sqlite_engine = create_engine('sqlite:///multi_db_demo.db', echo=False)
    products = get_expensive_products(sqlite_engine, 50)
    print(f"\n✅ SQLite: Found {len(products)} expensive products")
    for p in products:
        print(f"   - {p.name}: ${p.price}")
    
    # Same function works with PostgreSQL and MySQL!
    # (if they're available)


def task5_database_specific_features():
    """
    Task 5: Use database-specific features when needed
    
    Sometimes you need features specific to one database.
    """
    print("\n" + "=" * 60)
    print("Task 5: Database-Specific Features")
    print("=" * 60)
    
    # PostgreSQL-specific: UPSERT
    print("\n📌 PostgreSQL has INSERT ... ON CONFLICT:")
    print("""
    from sqlalchemy.dialects.postgresql import insert
    
    stmt = insert(products).values(id=1, name='Updated')
    stmt = stmt.on_conflict_do_update(
        index_elements=['id'],
        set_={'name': stmt.excluded.name}
    )
    # This only works on PostgreSQL!
    """)
    
    # MySQL-specific: REPLACE
    print("\n📌 MySQL has REPLACE (delete + insert):")
    print("""
    from sqlalchemy.dialects.mysql import insert
    
    stmt = insert(products).prefix_with('REPLACE')
    stmt = stmt.values(id=1, name='Updated')
    # This only works on MySQL!
    """)
    
    # SQLite-specific: Pragmas
    print("\n📌 SQLite has PRAGMA statements:")
    print("""
    with engine.connect() as conn:
        conn.execute(text("PRAGMA foreign_keys=ON"))
        conn.execute(text("PRAGMA journal_mode=WAL"))
    # SQLite-specific configuration
    """)


def main():
    print("=" * 60)
    print("Exercise 1: Multi-Database Setup")
    print("=" * 60)
    print("\n💡 Key Concept: SQLAlchemy provides database abstraction!")
    print("   Write once, run on SQLite, PostgreSQL, MySQL, Oracle, etc.")
    
    task1_sqlite_setup()
    task2_postgresql_setup()
    task3_mysql_setup()
    task4_database_agnostic_code()
    task5_database_specific_features()
    
    print("\n" + "=" * 60)
    print("✅ Exercise Complete!")
    print("=" * 60)
    print("\n📝 Key Learnings:")
    print("  1. Same SQLAlchemy code works across databases")
    print("  2. Only connection string changes")
    print("  3. Some database-specific features available when needed")
    print("  4. Start with SQLite (easy), move to PostgreSQL (production)")


if __name__ == "__main__":
    main()


# REFLECTION QUESTIONS:
#
# Q1: What changes when moving from SQLite to PostgreSQL?
# A:
#
# Q2: What are the benefits of database abstraction?
# A:
#
# Q3: When would you use database-specific features?
# A:
#
# Q4: Which database would you choose for a new project? Why?
# A:

