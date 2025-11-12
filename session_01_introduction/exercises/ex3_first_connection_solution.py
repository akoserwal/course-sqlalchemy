"""
Exercise 3: Your First SQLAlchemy Connection - SOLUTION
Duration: 15 minutes
Difficulty: Easy to Medium
"""

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError, IntegrityError, ProgrammingError


def task1_create_engines():
    """
    Task 1: Create different types of database engines
    """
    print("\n" + "=" * 60)
    print("Task 1: Creating Database Engines")
    print("=" * 60)
    
    # In-memory SQLite engine
    engine_memory = create_engine('sqlite:///:memory:', echo=False)
    print(f"✅ In-memory engine created: {engine_memory.url}")
    print(f"   Driver: {engine_memory.driver}")
    print(f"   Database: {engine_memory.url.database}")
    
    # File-based SQLite engine
    engine_file = create_engine('sqlite:///myapp.db', echo=False)
    print(f"\n✅ File-based engine created: {engine_file.url}")
    print(f"   Driver: {engine_file.driver}")
    print(f"   Database: {engine_file.url.database}")
    
    # Example PostgreSQL engine (won't connect unless you have PostgreSQL)
    # engine_postgres = create_engine('postgresql://user:password@localhost/mydb')
    # print(f"\n✅ PostgreSQL engine: {engine_postgres.url}")
    
    print("\n✅ Task 1 complete")


def task2_execute_queries():
    """
    Task 2: Execute various SQL queries using connections
    """
    print("\n" + "=" * 60)
    print("Task 2: Executing Queries")
    print("=" * 60)
    
    engine = create_engine('sqlite:///products_demo.db', echo=False)
    
    with engine.connect() as conn:
        # DDL: Create table
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0
            )
        '''))
        print("✅ Created products table")
        
        # Clear existing data
        conn.execute(text('DELETE FROM products'))
        
        # DML: Insert products
        products = [
            {"name": "Laptop", "price": 999.99, "stock": 15},
            {"name": "Mouse", "price": 25.50, "stock": 50},
            {"name": "Keyboard", "price": 75.00, "stock": 30},
            {"name": "Monitor", "price": 299.99, "stock": 20},
            {"name": "USB Cable", "price": 8.99, "stock": 100},
        ]
        
        for product in products:
            conn.execute(
                text("INSERT INTO products (name, price, stock) VALUES (:name, :price, :stock)"),
                product
            )
        print(f"✅ Inserted {len(products)} products")
        
        # DQL: Query products with price > 10
        print("\n📋 Products with price > $10:")
        result = conn.execute(
            text("SELECT name, price FROM products WHERE price > :min_price"),
            {"min_price": 10.0}
        )
        for row in result:
            print(f"   {row.name}: ${row.price}")
        
        # DML: Update stock
        conn.execute(
            text("UPDATE products SET stock = stock - :quantity WHERE name = :name"),
            {"quantity": 5, "name": "Laptop"}
        )
        print("\n✅ Updated Laptop stock (sold 5 units)")
        
        # DQL: Calculate total inventory value
        result = conn.execute(text("SELECT SUM(price * stock) as total_value FROM products"))
        total_value = result.scalar()
        print(f"💰 Total inventory value: ${total_value:,.2f}")
        
        # Commit all changes
        conn.commit()
        print("\n✅ All changes committed")
    
    print("✅ Task 2 complete")


def task3_transaction_management():
    """
    Task 3: Understand transaction management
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
    
    # Scenario 1: Successful transaction
    print("\n💰 Transferring $100 from Alice to Bob...")
    try:
        with engine.connect() as conn:
            # Subtract from Alice
            conn.execute(
                text("UPDATE accounts SET balance = balance - :amount WHERE name = :name"),
                {"amount": 100, "name": "Alice"}
            )
            
            # Add to Bob
            conn.execute(
                text("UPDATE accounts SET balance = balance + :amount WHERE name = :name"),
                {"amount": 100, "name": "Bob"}
            )
            
            # Commit transaction
            conn.commit()
            print("✅ Transfer successful")
    except Exception as e:
        print(f"❌ Transfer failed: {e}")
    
    # Check balances
    print("\nBalances after first transfer:")
    with engine.connect() as conn:
        result = conn.execute(text("SELECT name, balance FROM accounts"))
        for row in result:
            print(f"  {row.name}: ${row.balance}")
    
    # Scenario 2: Failed transaction (should rollback)
    print("\n❌ Attempting to transfer $2000 from Alice to Bob (should fail)...")
    try:
        with engine.connect() as conn:
            # This will fail because balance would be negative
            conn.execute(
                text("UPDATE accounts SET balance = balance - :amount WHERE name = :name"),
                {"amount": 2000, "name": "Alice"}
            )
            conn.commit()
    except IntegrityError as e:
        print(f"❌ Transaction failed: {e.orig}")
        print("✅ Transaction was automatically rolled back")
    
    # Check final balances - they should be unchanged from after first transfer
    print("\nFinal balances (should be unchanged after failed transfer):")
    with engine.connect() as conn:
        result = conn.execute(text("SELECT name, balance FROM accounts"))
        for row in result:
            print(f"  {row.name}: ${row.balance}")
    
    print("\n✅ Task 3 complete")
    print("\n💡 Key Learning: When an error occurs in a transaction,")
    print("   all changes are automatically rolled back!")


def task4_connection_pool():
    """
    Task 4: Understand connection pooling
    """
    print("\n" + "=" * 60)
    print("Task 4: Connection Pooling")
    print("=" * 60)
    
    # Create engine with custom pool settings
    engine = create_engine(
        'sqlite:///pooling_demo.db',
        pool_size=5,           # Keep 5 connections in the pool
        max_overflow=10,       # Allow 10 additional connections if needed
        echo_pool=False        # Set to True to see pool activity
    )
    
    print(f"✅ Engine created with pool settings:")
    print(f"   Pool size: {engine.pool.size()}")
    print(f"   Max overflow: 10")
    
    # Create multiple connections
    print("\n📊 Creating 3 connections from the pool...")
    connections = []
    for i in range(3):
        conn = engine.connect()
        connections.append(conn)
        print(f"   Connection {i+1} created")
    
    print(f"\n📊 Pool status:")
    print(f"   Checked out connections: {engine.pool.checkedout()}")
    
    # Close connections (return to pool)
    print("\n📊 Closing connections (returning to pool)...")
    for i, conn in enumerate(connections, 1):
        conn.close()
        print(f"   Connection {i} closed")
    
    print(f"\n📊 Pool status after closing:")
    print(f"   Checked out connections: {engine.pool.checkedout()}")
    
    # Dispose of the engine (closes all pooled connections)
    engine.dispose()
    print("\n✅ Engine disposed (all pooled connections closed)")
    
    print("\n✅ Task 4 complete")
    print("\n💡 Key Learning: Connection pools reuse connections for efficiency.")
    print("   Always close connections when done, but the pool keeps them ready")
    print("   for reuse instead of creating new ones each time!")


def bonus_task_error_handling():
    """
    Bonus Task: Handle common database errors
    """
    print("\n" + "=" * 60)
    print("Bonus Task: Error Handling")
    print("=" * 60)
    
    # Error 1: Connection error
    print("\n1️⃣ Testing connection error handling...")
    try:
        engine = create_engine('postgresql://user:wrong@nonexistent:5432/db')
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except OperationalError as e:
        print(f"   ✅ Caught OperationalError: Cannot connect to database")
        print(f"   Details: {str(e.orig)[:80]}...")
    
    # Error 2: SQL syntax error
    print("\n2️⃣ Testing SQL syntax error handling...")
    try:
        engine = create_engine('sqlite:///:memory:')
        with engine.connect() as conn:
            conn.execute(text("SELCT * FORM invalid_table"))  # Typo: SELCT instead of SELECT
    except ProgrammingError as e:
        print(f"   ✅ Caught ProgrammingError: Invalid SQL syntax")
        print(f"   Details: {str(e.orig)}")
    
    # Error 3: Constraint violation
    print("\n3️⃣ Testing constraint violation handling...")
    try:
        engine = create_engine('sqlite:///:memory:')
        with engine.connect() as conn:
            # Create table with UNIQUE constraint
            conn.execute(text('''
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY,
                    email TEXT UNIQUE
                )
            '''))
            
            # Insert first user
            conn.execute(text("INSERT INTO users (email) VALUES ('test@example.com')"))
            
            # Try to insert duplicate email
            conn.execute(text("INSERT INTO users (email) VALUES ('test@example.com')"))
            conn.commit()
    except IntegrityError as e:
        print(f"   ✅ Caught IntegrityError: UNIQUE constraint violation")
        print(f"   Details: {str(e.orig)}")
    
    print("\n✅ Bonus task complete")
    print("\n💡 Key Learning: Always handle database errors gracefully!")
    print("   - OperationalError: Connection issues")
    print("   - ProgrammingError: SQL syntax errors")
    print("   - IntegrityError: Constraint violations")


def main():
    """Run all tasks"""
    print("=" * 60)
    print("Exercise 3: Your First SQLAlchemy Connection - SOLUTION")
    print("=" * 60)
    
    task1_create_engines()
    task2_execute_queries()
    task3_transaction_management()
    task4_connection_pool()
    bonus_task_error_handling()
    
    print("\n" + "=" * 60)
    print("✅ All Tasks Complete!")
    print("=" * 60)
    print("\n💡 Key Learnings:")
    print("  ✅ Engines manage database connections")
    print("  ✅ Connections execute SQL statements")
    print("  ✅ Transactions ensure ACID properties")
    print("  ✅ Context managers handle cleanup automatically")
    print("  ✅ Connection pools improve performance")
    print("  ✅ Always handle errors gracefully")
    
    print("\n🎯 Next Steps:")
    print("  Continue to Session 2: ACID Properties Deep Dive")


if __name__ == "__main__":
    main()

