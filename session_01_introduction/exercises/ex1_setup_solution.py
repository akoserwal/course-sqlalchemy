"""
Exercise 1: Environment Setup - SOLUTION
Duration: 10 minutes
Difficulty: Easy
"""

import sqlalchemy
from sqlalchemy import create_engine, text, MetaData
from sqlalchemy.orm import declarative_base, Session


def check_sqlalchemy_version():
    """
    Task 1: Print the SQLAlchemy version
    """
    print(f"SQLAlchemy version: {sqlalchemy.__version__}")
    
    # Verify it's 2.0 or higher
    major_version = int(sqlalchemy.__version__.split('.')[0])
    if major_version >= 2:
        print("✅ Version 2.0+ detected (modern syntax supported)")
    else:
        print("⚠️  Consider upgrading to SQLAlchemy 2.0+")


def test_basic_imports():
    """
    Task 2: Test importing key SQLAlchemy components
    """
    print(f"✅ create_engine: {create_engine}")
    print(f"✅ text: {text}")
    print(f"✅ MetaData: {MetaData}")
    print(f"✅ declarative_base: {declarative_base}")
    print(f"✅ Session: {Session}")
    print("\n✅ All imports successful!")


def create_memory_database():
    """
    Task 3: Create an in-memory SQLite database
    """
    # Create engine for in-memory SQLite database
    engine = create_engine('sqlite:///:memory:', echo=True)
    
    # Test the connection
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 'Hello SQLAlchemy!' as greeting"))
        greeting = result.scalar()
        print(f"\n✅ Database says: {greeting}")
        
        # Let's also create a simple table and query it
        conn.execute(text("""
            CREATE TABLE test (
                id INTEGER PRIMARY KEY,
                message TEXT
            )
        """))
        
        conn.execute(text("INSERT INTO test (message) VALUES ('Setup successful!')"))
        conn.commit()
        
        result = conn.execute(text("SELECT message FROM test"))
        message = result.scalar()
        print(f"✅ Retrieved from database: {message}")


def main():
    """Run all setup checks"""
    print("=" * 60)
    print("SQLAlchemy Environment Setup Check")
    print("=" * 60)
    
    print("\n1. Checking SQLAlchemy version...")
    check_sqlalchemy_version()
    
    print("\n2. Testing basic imports...")
    test_basic_imports()
    
    print("\n3. Creating in-memory database...")
    create_memory_database()
    
    print("\n" + "=" * 60)
    print("✅ Setup Complete! You're ready to continue.")
    print("=" * 60)


if __name__ == "__main__":
    main()

