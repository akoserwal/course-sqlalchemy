"""
Exercise 3: Your First SQLAlchemy Connection
Duration: 15 minutes
Difficulty: Easy to Medium

OBJECTIVE:
Learn to work with SQLAlchemy engines, connections, and transactions.
Understand connection lifecycle and resource management.

TASKS:
1. Create engines for different databases
2. Execute queries using connections
3. Understand transaction management
4. Handle errors gracefully
"""

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError, IntegrityError


def task1_create_engines():
    """
    Task 1: Create different types of database engines
    
    Create engines for:
    - SQLite in-memory database
    - SQLite file-based database
    - (Bonus) If you have PostgreSQL/MySQL installed, create an engine for that
    """
    print("\n" + "=" * 60)
    print("Task 1: Creating Database Engines")
    print("=" * 60)
    
    # TODO: Create an in-memory SQLite engine
    # Hint: engine_memory = create_engine('sqlite:///:memory:', echo=True)
    
    # TODO: Create a file-based SQLite engine called 'myapp.db'
    
    # TODO: Print information about each engine
    # Hint: print(f"Engine URL: {engine.url}")
    
    print("✅ Task 1 complete")


def task2_execute_queries():
    """
    Task 2: Execute various SQL queries using connections
    
    Practice different types of queries:
    - DDL (Data Definition Language): CREATE TABLE
    - DML (Data Manipulation Language): INSERT, UPDATE, DELETE
    - DQL (Data Query Language): SELECT
    """
    print("\n" + "=" * 60)
    print("Task 2: Executing Queries")
    print("=" * 60)
    
    # TODO: Create an engine
    
    # TODO: Open a connection using context manager
    # with engine.connect() as conn:
    
        # TODO: Create a 'products' table with columns:
        # - id (INTEGER PRIMARY KEY)
        # - name (TEXT NOT NULL)
        # - price (REAL)
        # - stock (INTEGER)
        
        # TODO: Insert 3-5 products
        
        # TODO: Query all products where price > 10
        
        # TODO: Update stock for one product
        
        # TODO: Calculate total inventory value (SUM(price * stock))
        
        # TODO: Don't forget to commit!
    
    print("✅ Task 2 complete")


def task3_transaction_management():
    """
    Task 3: Understand transaction management
    
    Demonstrate:
    - Automatic commit with context manager
    - Manual commit
    - Rollback on error
    """
    print("\n" + "=" * 60)
    print("Task 3: Transaction Management")
    print("=" * 60)
    
    engine = create_engine('sqlite:///transactions_demo.db', echo=False)
    
    # Setup: Create accounts table
    with engine.connect() as conn:
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                balance REAL NOT NULL CHECK(balance >= 0)
            )
        '''))
        conn.execute(text('DELETE FROM accounts'))
        conn.execute(text("INSERT INTO accounts (name, balance) VALUES ('Alice', 1000)"))
        conn.execute(text("INSERT INTO accounts (name, balance) VALUES ('Bob', 500)"))
        conn.commit()
    
    print("Initial balances:")
    with engine.connect() as conn:
        result = conn.execute(text("SELECT name, balance FROM accounts"))
        for row in result:
            print(f"  {row.name}: ${row.balance}")
    
    # TODO: Scenario 1 - Successful transaction
    # Transfer $100 from Alice to Bob
    # Both operations should succeed
    print("\n💰 Transferring $100 from Alice to Bob...")
    
    # TODO: Use a connection context manager
    # TODO: Subtract 100 from Alice
    # TODO: Add 100 to Bob
    # TODO: Commit the transaction
    
    
    # TODO: Scenario 2 - Failed transaction (should rollback)
    # Try to transfer $2000 from Alice to Bob
    # This should fail because Alice doesn't have enough money
    # The CHECK constraint will trigger an error
    print("\n❌ Attempting to transfer $2000 from Alice to Bob (should fail)...")
    
    # TODO: Wrap in try-except
    # try:
    #     with engine.connect() as conn:
    #         # Try to subtract 2000 from Alice (balance would be negative)
    #         # This should raise IntegrityError
    #         conn.execute(...)
    #         conn.commit()
    # except IntegrityError as e:
    #     print(f"Transaction failed: {e}")
    #     print("Transaction was automatically rolled back")
    
    
    # TODO: Check final balances
    # Alice should have $900 (1000 - 100)
    # Bob should have $600 (500 + 100)
    
    print("\n✅ Task 3 complete")


def task4_connection_pool():
    """
    Task 4: Understand connection pooling
    
    Learn about:
    - Engine connection pool
    - Pool size and overflow
    - Connection lifecycle
    """
    print("\n" + "=" * 60)
    print("Task 4: Connection Pooling")
    print("=" * 60)
    
    # TODO: Create an engine with custom pool settings
    # Hint: engine = create_engine(
    #           'sqlite:///pooling_demo.db',
    #           pool_size=5,
    #           max_overflow=10,
    #           echo_pool=True  # Shows pool activity
    #       )
    
    # TODO: Check pool status
    # Hint: print(f"Pool size: {engine.pool.size()}")
    
    # TODO: Create multiple connections and observe pool behavior
    # connections = []
    # for i in range(3):
    #     conn = engine.connect()
    #     connections.append(conn)
    #     print(f"Created connection {i+1}")
    
    # TODO: Close all connections
    # for conn in connections:
    #     conn.close()
    
    # TODO: Dispose of the engine
    # engine.dispose()
    
    print("\n✅ Task 4 complete")


def bonus_task_error_handling():
    """
    Bonus Task: Handle common database errors
    
    Practice handling:
    - Connection errors
    - SQL syntax errors
    - Constraint violations
    """
    print("\n" + "=" * 60)
    print("Bonus Task: Error Handling")
    print("=" * 60)
    
    # TODO: Try connecting to a non-existent PostgreSQL database
    # Handle OperationalError
    
    # TODO: Execute invalid SQL
    # Handle ProgrammingError
    
    # TODO: Violate a UNIQUE constraint
    # Handle IntegrityError
    
    print("✅ Bonus task complete")


def main():
    """Run all tasks"""
    print("=" * 60)
    print("Exercise 3: Your First SQLAlchemy Connection")
    print("=" * 60)
    
    task1_create_engines()
    task2_execute_queries()
    task3_transaction_management()
    task4_connection_pool()
    
    # Uncomment when you're ready:
    # bonus_task_error_handling()
    
    print("\n" + "=" * 60)
    print("✅ All Tasks Complete!")
    print("=" * 60)
    print("\n💡 Key Learnings:")
    print("  - Engines manage database connections")
    print("  - Connections execute SQL statements")
    print("  - Transactions ensure ACID properties")
    print("  - Context managers handle cleanup automatically")
    print("  - Connection pools improve performance")


if __name__ == "__main__":
    main()

