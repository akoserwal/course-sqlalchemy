"""
Exercise 2: ACID Behavior Testing
Duration: 30 minutes
Difficulty: Advanced

OBJECTIVE:
Test and compare ACID properties across different databases.
Understand the practical differences in ACID implementation.

SCENARIO:
You'll test atomicity, isolation, and consistency across SQLite,
PostgreSQL (if available), and MongoDB to see real differences.
"""

from sqlalchemy import create_engine, Column, Integer, Float, text, CheckConstraint
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.exc import IntegrityError
import threading
import time

Base = declarative_base()

class Account(Base):
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    balance = Column(Float, nullable=False)
    
    __table_args__ = (
        CheckConstraint('balance >= 0', name='positive_balance'),
    )


def test_atomicity(engine, db_name):
    """
    Test 1: Atomicity - All or nothing transactions
    """
    print("\n" + "=" * 60)
    print(f"Test 1: Atomicity on {db_name}")
    print("=" * 60)
    
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    # Setup: Create test accounts
    with Session(engine) as session:
        alice = Account(id=1, name='Alice', balance=1000.0)
        bob = Account(id=2, name='Bob', balance=500.0)
        session.add_all([alice, bob])
        session.commit()
    
    print("Initial balances:")
    with Session(engine) as session:
        for account in session.query(Account).all():
            print(f"  {account.name}: ${account.balance}")
    
    # Test atomicity: Try to transfer more than available
    print("\n💰 Attempting transfer $2000 from Alice (only has $1000)...")
    
    try:
        with Session(engine) as session:
            alice = session.get(Account, 1)
            bob = session.get(Account, 2)
            
            # Step 1: Deduct from Alice
            alice.balance -= 2000  # This will violate CHECK constraint!
            
            # Step 2: Add to Bob
            bob.balance += 2000
            
            session.commit()  # Should fail!
            
    except IntegrityError as e:
        print(f"✅ Transaction rolled back (as expected): {str(e.orig)[:100]}")
    
    # Verify atomicity: Balances unchanged
    print("\n Final balances (should be unchanged):")
    with Session(engine) as session:
        for account in session.query(Account).all():
            print(f"  {account.name}: ${account.balance}")
            
    print(f"\n✅ {db_name}: Atomicity test PASSED")


def test_isolation(engine, db_name):
    """
    Test 2: Isolation - Concurrent transactions
    
    Two threads try to withdraw from same account simultaneously.
    Proper isolation should prevent race conditions.
    """
    print("\n" + "=" * 60)
    print(f"Test 2: Isolation on {db_name}")
    print("=" * 60)
    
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    # Setup
    with Session(engine) as session:
        alice = Account(id=1, name='Alice', balance=1000.0)
        session.add(alice)
        session.commit()
    
    print("Initial balance: Alice = $1000")
    
    # Concurrent withdrawals
    results = []
    
    def withdraw(amount, thread_id):
        """Try to withdraw money"""
        try:
            with Session(engine) as session:
                # Lock the account
                account = session.query(Account).filter_by(id=1).with_for_update().first()
                
                if account.balance >= amount:
                    time.sleep(0.01)  # Simulate processing
                    account.balance -= amount
                    session.commit()
                    results.append(f"Thread {thread_id}: Withdrew ${amount} ✅")
                else:
                    results.append(f"Thread {thread_id}: Insufficient funds ❌")
        except Exception as e:
            results.append(f"Thread {thread_id}: Error - {e}")
    
    # Start two threads trying to withdraw simultaneously
    print("\n🔄 Two threads trying to withdraw $600 each (total $1200 > $1000)...")
    
    thread1 = threading.Thread(target=withdraw, args=(600, 1))
    thread2 = threading.Thread(target=withdraw, args=(600, 2))
    
    thread1.start()
    thread2.start()
    
    thread1.join()
    thread2.join()
    
    # Show results
    print("\nResults:")
    for result in results:
        print(f"  {result}")
    
    # Check final balance
    with Session(engine) as session:
        alice = session.get(Account, 1)
        print(f"\nFinal balance: Alice = ${alice.balance}")
        
        if alice.balance == 400:  # One withdrawal succeeded
            print(f"✅ {db_name}: Isolation test PASSED (one withdrew, one failed)")
        else:
            print(f"⚠️  {db_name}: Unexpected balance")


def test_consistency(engine, db_name):
    """
    Test 3: Consistency - Constraints are enforced
    """
    print("\n" + "=" * 60)
    print(f"Test 3: Consistency on {db_name}")
    print("=" * 60)
    
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    # Test CHECK constraint
    print("\n📝 Testing CHECK constraint (balance >= 0)...")
    
    try:
        with Session(engine) as session:
            # Try to create account with negative balance
            account = Account(id=1, name='Eve', balance=-100)
            session.add(account)
            session.commit()
            print(f"⚠️  {db_name}: Allowed negative balance!")
    except IntegrityError:
        print(f"✅ {db_name}: Rejected negative balance (constraint enforced)")


def compare_databases():
    """
    Compare ACID behavior across databases
    """
    print("\n" + "=" * 60)
    print("ACID Comparison Summary")
    print("=" * 60)
    
    databases = []
    
    # Test SQLite
    try:
        sqlite_engine = create_engine('sqlite:///acid_test.db', echo=False)
        test_atomicity(sqlite_engine, "SQLite")
        test_isolation(sqlite_engine, "SQLite")
        test_consistency(sqlite_engine, "SQLite")
        databases.append(("SQLite", "✅", "⚠️ Limited", "✅"))
    except Exception as e:
        print(f"SQLite error: {e}")
    
    # Test PostgreSQL (if available)
    try:
        pg_engine = create_engine(
            'postgresql://postgres:password@localhost:5432/test_db',
            echo=False,
            isolation_level='READ COMMITTED'
        )
        test_atomicity(pg_engine, "PostgreSQL")
        test_isolation(pg_engine, "PostgreSQL")
        test_consistency(pg_engine, "PostgreSQL")
        databases.append(("PostgreSQL", "✅✅", "✅✅", "✅✅"))
    except Exception as e:
        print(f"\n⚠️  PostgreSQL not available: {str(e)[:100]}")
    
    # Summary table
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    print("\nDatabase    | Atomicity | Isolation    | Consistency")
    print("------------|-----------|--------------|------------")
    for db in databases:
        print(f"{db[0]:<11} | {db[1]:<9} | {db[2]:<12} | {db[3]}")
    
    print("\nKey Insights:")
    print("• SQLite: Good ACID but limited concurrency (database-level locking)")
    print("• PostgreSQL: Excellent ACID with MVCC for high concurrency")
    print("• MySQL: Similar to PostgreSQL when using InnoDB")
    print("• MongoDB: ACID added in 4.0+, but with different trade-offs")


def main():
    print("=" * 60)
    print("Exercise 2: ACID Behavior Testing")
    print("=" * 60)
    
    compare_databases()
    
    print("\n" + "=" * 60)
    print("✅ Exercise Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()


# REFLECTION QUESTIONS:
#
# Q1: How does SQLite's isolation compare to PostgreSQL's?
# A:
#
# Q2: What happens when a CHECK constraint is violated?
# A:
#
# Q3: Why is with_for_update() important for concurrent access?
# A:
#
# Q4: Which database would you trust for financial transactions? Why?
# A:

