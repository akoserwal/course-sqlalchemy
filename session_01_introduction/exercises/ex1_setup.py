"""
Exercise 1: Environment Setup
Duration: 10 minutes
Difficulty: Easy

OBJECTIVE:
Verify that your development environment is correctly set up with all
required packages and that you can successfully import SQLAlchemy.

TASKS:
1. Verify SQLAlchemy installation
2. Check the version
3. Test basic imports
4. Create a simple in-memory database
"""

# TODO: Import SQLAlchemy
# Hint: from sqlalchemy import ...


def check_sqlalchemy_version():
    """
    Task 1: Print the SQLAlchemy version
    Expected output: Should be 2.0.x or higher
    """
    # TODO: Import sqlalchemy and print its __version__
    pass


def test_basic_imports():
    """
    Task 2: Test importing key SQLAlchemy components
    Import and print the name of each component
    """
    # TODO: Import these components from sqlalchemy:
    # - create_engine
    # - text
    # - MetaData
    
    # TODO: Import these from sqlalchemy.orm:
    # - declarative_base
    # - Session
    
    print("✅ All imports successful!")


def create_memory_database():
    """
    Task 3: Create an in-memory SQLite database
    This proves you can create database connections
    """
    # TODO: Import create_engine from sqlalchemy
    
    # TODO: Create an engine with SQLite in-memory database
    # Hint: Use 'sqlite:///:memory:' as the connection string
    
    # TODO: Test the connection by executing a simple query
    # Hint: with engine.connect() as conn:
    #           result = conn.execute(text("SELECT 'Hello SQLAlchemy!'"))
    #           print(result.scalar())
    
    pass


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

