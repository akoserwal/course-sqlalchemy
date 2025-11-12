"""
Exercise 1: Understanding Isolation Levels

Explore the four standard isolation levels:
- READ UNCOMMITTED
- READ COMMITTED
- REPEATABLE READ
- SERIALIZABLE

Learn about concurrency phenomena:
- Dirty Read
- Non-Repeatable Read
- Phantom Read
"""

from sqlalchemy import create_engine, Column, Integer, String, event
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy import text
import threading
import time

Base = declarative_base()


class Account(Base):
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    balance = Column(Integer)


# ============================================================================
# PROBLEM 1: Dirty Read
# ============================================================================

def demonstrate_dirty_read():
    """
    Dirty Read: Reading uncommitted data from another transaction
    
    Scenario:
    1. Transaction A updates balance to 1000 but doesn't commit
    2. Transaction B reads balance (sees 1000)
    3. Transaction A rolls back
    4. Transaction B has read "dirty" data that never existed!
    """
    print("\n=== Problem 1: Dirty Read ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create test account
    with Session(engine) as session:
        account = Account(id=1, name="John", balance=500)
        session.add(account)
        session.commit()
    
    results = {}
    
    def transaction_a():
        """Update balance but rollback"""
        with Session(engine) as session:
            # Set isolation level to READ UNCOMMITTED
            # Note: SQLite doesn't fully support this
            account = session.get(Account, 1)
            print(f"   [TX-A] Original balance: {account.balance}")
            
            account.balance = 1000
            print(f"   [TX-A] Updated to: {account.balance} (not committed yet)")
            
            time.sleep(0.5)  # Let TX-B read
            
            session.rollback()
            print(f"   [TX-A] Rolled back!")
    
    def transaction_b():
        """Read balance (might see dirty data)"""
        time.sleep(0.2)  # Let TX-A update first
        
        with Session(engine) as session:
            account = session.get(Account, 1)
            results['tx_b_read'] = account.balance
            print(f"   [TX-B] Read balance: {account.balance}")
            print(f"   [TX-B] Is this committed data? 🤔")
    
    # Run transactions
    t1 = threading.Thread(target=transaction_a)
    t2 = threading.Thread(target=transaction_b)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    # Check final balance
    with Session(engine) as session:
        account = session.get(Account, 1)
        print(f"\n   Final balance: {account.balance}")
        print(f"   TX-B read: {results.get('tx_b_read')}")
        
        if results.get('tx_b_read') != account.balance:
            print(f"   ⚠️  DIRTY READ! TX-B read uncommitted data!")
        else:
            print(f"   ✅ No dirty read (isolation level prevents it)")


# ============================================================================
# PROBLEM 2: Non-Repeatable Read
# ============================================================================

def demonstrate_non_repeatable_read():
    """
    Non-Repeatable Read: Same query returns different results within a transaction
    
    Scenario:
    1. Transaction A reads balance (gets 500)
    2. Transaction B updates balance to 1000 and commits
    3. Transaction A reads balance again (gets 1000)
    4. Same transaction, different results!
    """
    print("\n=== Problem 2: Non-Repeatable Read ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create test account
    with Session(engine) as session:
        account = Account(id=1, name="Jane", balance=500)
        session.add(account)
        session.commit()
    
    results = {}
    
    def transaction_a():
        """Read twice"""
        with Session(engine) as session:
            # First read
            account = session.get(Account, 1)
            first_read = account.balance
            print(f"   [TX-A] First read: {first_read}")
            results['first_read'] = first_read
            
            time.sleep(0.5)  # Let TX-B update
            
            # Second read (refresh from database)
            session.expire(account)
            account = session.get(Account, 1)
            second_read = account.balance
            print(f"   [TX-A] Second read: {second_read}")
            results['second_read'] = second_read
            
            if first_read != second_read:
                print(f"   ⚠️  NON-REPEATABLE READ! Data changed mid-transaction!")
    
    def transaction_b():
        """Update balance"""
        time.sleep(0.2)  # Let TX-A read first
        
        with Session(engine) as session:
            account = session.get(Account, 1)
            account.balance = 1000
            session.commit()
            print(f"   [TX-B] Updated balance to 1000 and committed")
    
    # Run transactions
    t1 = threading.Thread(target=transaction_a)
    t2 = threading.Thread(target=transaction_b)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()


# ============================================================================
# PROBLEM 3: Phantom Read
# ============================================================================

def demonstrate_phantom_read():
    """
    Phantom Read: New rows appear/disappear within a transaction
    
    Scenario:
    1. Transaction A counts accounts (gets 1)
    2. Transaction B inserts a new account and commits
    3. Transaction A counts again (gets 2)
    4. A "phantom" row appeared!
    """
    print("\n=== Problem 3: Phantom Read ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create initial account
    with Session(engine) as session:
        account = Account(id=1, name="Alice", balance=500)
        session.add(account)
        session.commit()
    
    results = {}
    
    def transaction_a():
        """Count twice"""
        with Session(engine) as session:
            # First count
            count1 = session.query(Account).count()
            print(f"   [TX-A] First count: {count1}")
            results['first_count'] = count1
            
            time.sleep(0.5)  # Let TX-B insert
            
            # Second count
            count2 = session.query(Account).count()
            print(f"   [TX-A] Second count: {count2}")
            results['second_count'] = count2
            
            if count1 != count2:
                print(f"   ⚠️  PHANTOM READ! New rows appeared!")
    
    def transaction_b():
        """Insert account"""
        time.sleep(0.2)  # Let TX-A count first
        
        with Session(engine) as session:
            account = Account(id=2, name="Bob", balance=300)
            session.add(account)
            session.commit()
            print(f"   [TX-B] Inserted new account and committed")
    
    # Run transactions
    t1 = threading.Thread(target=transaction_a)
    t2 = threading.Thread(target=transaction_b)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()


# ============================================================================
# EXERCISE 1: Set Isolation Levels
# ============================================================================

def exercise_1_set_isolation_level():
    """
    Practice setting isolation levels in SQLAlchemy
    
    Tasks:
    1. Create engine with isolation level
    2. Set isolation level per session
    3. Set isolation level per transaction
    """
    print("\n=== Exercise 1: Setting Isolation Levels ===")
    
    # Method 1: Engine level
    print("\n1. Engine-wide isolation level:")
    engine = create_engine(
        'sqlite:///:memory:',
        isolation_level="SERIALIZABLE"
    )
    print("   ✅ All sessions use SERIALIZABLE")
    
    # Method 2: Session level (PostgreSQL)
    print("\n2. Per-session isolation level:")
    # TODO: Set isolation level for specific session
    # Hint: Use execution_options
    
    # Method 3: Transaction level
    print("\n3. Per-transaction isolation level:")
    # TODO: Begin transaction with specific isolation
    # Hint: session.begin(isolation_level=...)


# ============================================================================
# EXERCISE 2: Compare Isolation Levels
# ============================================================================

def exercise_2_compare_levels():
    """
    Compare behavior at different isolation levels
    
    Tasks:
    1. Run same scenario at READ COMMITTED
    2. Run same scenario at REPEATABLE READ
    3. Run same scenario at SERIALIZABLE
    4. Document the differences
    """
    print("\n=== Exercise 2: Compare Isolation Levels ===")
    
    print("\n📊 Isolation Level Comparison:")
    print("\n| Level              | Dirty Read | Non-Repeatable | Phantom |")
    print("|-------------------|------------|----------------|---------|")
    print("| READ UNCOMMITTED  | Possible   | Possible       | Possible|")
    print("| READ COMMITTED    | Prevented  | Possible       | Possible|")
    print("| REPEATABLE READ   | Prevented  | Prevented      | Possible|")
    print("| SERIALIZABLE      | Prevented  | Prevented      | Prevented|")
    
    # TODO: Create test scenarios for each level
    # TODO: Document actual behavior
    pass


# ============================================================================
# EXERCISE 3: Choose Right Isolation Level
# ============================================================================

def exercise_3_choose_isolation():
    """
    Decide which isolation level to use for different scenarios
    """
    print("\n=== Exercise 3: Choosing Isolation Levels ===")
    
    scenarios = [
        {
            "scenario": "Reading account balance for display",
            "correct": "READ COMMITTED",
            "reason": "Stale data OK, performance matters"
        },
        {
            "scenario": "Bank transfer between accounts",
            "correct": "SERIALIZABLE",
            "reason": "Must prevent lost updates"
        },
        {
            "scenario": "Generating analytics report",
            "correct": "REPEATABLE READ",
            "reason": "Need consistent snapshot"
        },
        {
            "scenario": "High-volume insert operations",
            "correct": "READ COMMITTED",
            "reason": "Balance performance and consistency"
        }
    ]
    
    print("\n🎯 Scenario Analysis:")
    for i, s in enumerate(scenarios, 1):
        print(f"\n{i}. {s['scenario']}")
        print(f"   Recommended: {s['correct']}")
        print(f"   Reason: {s['reason']}")
    
    # TODO: Add your own scenarios
    # TODO: Justify isolation level choice


# ============================================================================
# EXERCISE 4: Handle Serialization Failures
# ============================================================================

def exercise_4_serialization_failures():
    """
    Handle serialization failures (deadlocks, conflicts)
    
    Tasks:
    1. Create scenario that causes serialization failure
    2. Implement retry logic
    3. Use exponential backoff
    4. Log failures for monitoring
    """
    print("\n=== Exercise 4: Handling Serialization Failures ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create test accounts
    with Session(engine) as session:
        session.add(Account(id=1, name="Alice", balance=1000))
        session.add(Account(id=2, name="Bob", balance=1000))
        session.commit()
    
    def transfer_with_retry(from_id, to_id, amount, max_retries=3):
        """Transfer with retry on serialization failure"""
        for attempt in range(max_retries):
            try:
                with Session(engine) as session:
                    # TODO: Implement transfer with high isolation
                    # TODO: Catch serialization errors
                    # TODO: Retry with exponential backoff
                    
                    from_account = session.get(Account, from_id)
                    to_account = session.get(Account, to_id)
                    
                    from_account.balance -= amount
                    to_account.balance += amount
                    
                    session.commit()
                    print(f"   ✅ Transfer succeeded on attempt {attempt + 1}")
                    return True
                    
            except Exception as e:
                print(f"   ⚠️  Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    backoff = 2 ** attempt  # Exponential backoff
                    time.sleep(backoff * 0.1)
                else:
                    print(f"   ❌ Transfer failed after {max_retries} attempts")
                    return False
    
    # TODO: Test concurrent transfers
    # TODO: Observe retry behavior


# ============================================================================
# REFLECTION QUESTIONS
# ============================================================================

REFLECTION_QUESTIONS = """
1. Why doesn't everyone just use SERIALIZABLE?
   Hint: Think about performance trade-offs

2. Which isolation level is the default in most databases?
   Hint: It's a balance between consistency and performance

3. Can you have a dirty read in SERIALIZABLE mode?
   Hint: What does SERIALIZABLE prevent?

4. When would you use READ UNCOMMITTED?
   Hint: When is dirty data acceptable?

5. How do isolation levels relate to ACID properties?
   Hint: Which letter does isolation affect most?

6. What's the difference between REPEATABLE READ and SERIALIZABLE?
   Hint: Phantom reads!
"""


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 1: Isolation Levels")
    print("=" * 60)
    
    demonstrate_dirty_read()
    demonstrate_non_repeatable_read()
    demonstrate_phantom_read()
    
    exercise_1_set_isolation_level()
    exercise_2_compare_levels()
    exercise_3_choose_isolation()
    exercise_4_serialization_failures()
    
    print("\n" + "=" * 60)
    print("REFLECTION QUESTIONS")
    print("=" * 60)
    print(REFLECTION_QUESTIONS)
    
    print("\n💡 Key Takeaways:")
    print("   • Isolation levels balance consistency vs performance")
    print("   • Higher isolation = fewer anomalies but slower")
    print("   • Choose based on your specific requirements")
    print("   • Always handle serialization failures gracefully")
    print("   • Most apps use READ COMMITTED or REPEATABLE READ")

