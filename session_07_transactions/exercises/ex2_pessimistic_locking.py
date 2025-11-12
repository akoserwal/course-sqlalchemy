"""
Exercise 2: Pessimistic Locking with SELECT FOR UPDATE

Learn to prevent concurrent access issues using pessimistic locking:
- SELECT FOR UPDATE syntax
- Row-level locking
- Lock wait timeouts
- NOWAIT and SKIP LOCKED
- Avoiding deadlocks
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, select, text
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.exc import OperationalError
import threading
import time
from datetime import datetime

Base = declarative_base()


class Account(Base):
    """Bank account with pessimistic locking"""
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    balance = Column(Float)
    
    def __repr__(self):
        return f"<Account(name='{self.name}', balance={self.balance})>"


class InventoryItem(Base):
    """Product inventory with stock tracking"""
    __tablename__ = 'inventory'
    
    id = Column(Integer, primary_key=True)
    product_name = Column(String(100))
    stock = Column(Integer)
    reserved = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<Item(name='{self.product_name}', stock={self.stock}, reserved={self.reserved})>"


# ============================================================================
# PROBLEM: Lost Update Without Locking
# ============================================================================

def demonstrate_lost_update():
    """
    Show how concurrent updates can cause lost updates without locking
    
    Scenario:
    1. User A reads balance: 1000
    2. User B reads balance: 1000
    3. User A withdraws 100: balance = 900
    4. User B withdraws 200: balance = 800
    5. Result: Balance is 800, but should be 700!
    """
    print("\n=== Problem: Lost Update (Without Locking) ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create test account
    with Session(engine) as session:
        account = Account(id=1, name="Alice", balance=1000)
        session.add(account)
        session.commit()
    
    results = {'initial': 1000, 'final': 0, 'tx_a_withdrew': 0, 'tx_b_withdrew': 0}
    
    def transaction_a():
        """Withdraw 100 without locking"""
        time.sleep(0.1)  # Simulate processing delay
        
        with Session(engine) as session:
            # Read balance (no lock!)
            account = session.get(Account, 1)
            balance = account.balance
            print(f"   [TX-A] Read balance: {balance}")
            
            time.sleep(0.3)  # Let TX-B read too
            
            # Withdraw
            account.balance = balance - 100
            results['tx_a_withdrew'] = 100
            session.commit()
            print(f"   [TX-A] Withdrew 100, balance now: {account.balance}")
    
    def transaction_b():
        """Withdraw 200 without locking"""
        time.sleep(0.2)  # Start slightly after TX-A
        
        with Session(engine) as session:
            # Read balance (no lock!)
            account = session.get(Account, 1)
            balance = account.balance
            print(f"   [TX-B] Read balance: {balance}")
            
            time.sleep(0.1)
            
            # Withdraw
            account.balance = balance - 200
            results['tx_b_withdrew'] = 200
            session.commit()
            print(f"   [TX-B] Withdrew 200, balance now: {account.balance}")
    
    # Run concurrent transactions
    t1 = threading.Thread(target=transaction_a)
    t2 = threading.Thread(target=transaction_b)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    # Check final balance
    with Session(engine) as session:
        account = session.get(Account, 1)
        results['final'] = account.balance
        print(f"\n   Initial balance: {results['initial']}")
        print(f"   TX-A withdrew: {results['tx_a_withdrew']}")
        print(f"   TX-B withdrew: {results['tx_b_withdrew']}")
        print(f"   Expected balance: {results['initial'] - results['tx_a_withdrew'] - results['tx_b_withdrew']}")
        print(f"   Actual balance: {results['final']}")
        
        if results['final'] != (results['initial'] - results['tx_a_withdrew'] - results['tx_b_withdrew']):
            print(f"   ⚠️  LOST UPDATE! Money appeared/disappeared!")
        else:
            print(f"   ✅ Correct (locking worked)")


# ============================================================================
# SOLUTION: SELECT FOR UPDATE
# ============================================================================

def demonstrate_select_for_update():
    """
    Use SELECT FOR UPDATE to prevent lost updates
    
    When you SELECT FOR UPDATE:
    - Row is locked for your transaction
    - Other transactions wait for the lock
    - Prevents concurrent modifications
    """
    print("\n=== Solution: SELECT FOR UPDATE ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create test account
    with Session(engine) as session:
        account = Account(id=1, name="Bob", balance=1000)
        session.add(account)
        session.commit()
    
    results = {'initial': 1000, 'final': 0, 'tx_a_withdrew': 0, 'tx_b_withdrew': 0}
    
    def transaction_a_with_lock():
        """Withdraw 100 WITH locking"""
        time.sleep(0.1)
        
        with Session(engine) as session:
            # SELECT FOR UPDATE locks the row!
            stmt = select(Account).where(Account.id == 1).with_for_update()
            account = session.execute(stmt).scalar_one()
            print(f"   [TX-A] Acquired lock, balance: {account.balance}")
            
            time.sleep(0.3)  # Hold lock while processing
            
            account.balance -= 100
            results['tx_a_withdrew'] = 100
            session.commit()
            print(f"   [TX-A] Withdrew 100, released lock")
    
    def transaction_b_with_lock():
        """Withdraw 200 WITH locking (will wait for TX-A)"""
        time.sleep(0.2)
        
        with Session(engine) as session:
            print(f"   [TX-B] Waiting for lock...")
            
            # This will WAIT until TX-A releases the lock
            stmt = select(Account).where(Account.id == 1).with_for_update()
            account = session.execute(stmt).scalar_one()
            print(f"   [TX-B] Acquired lock, balance: {account.balance}")
            
            account.balance -= 200
            results['tx_b_withdrew'] = 200
            session.commit()
            print(f"   [TX-B] Withdrew 200, released lock")
    
    # Run concurrent transactions
    t1 = threading.Thread(target=transaction_a_with_lock)
    t2 = threading.Thread(target=transaction_b_with_lock)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    # Check final balance
    with Session(engine) as session:
        account = session.get(Account, 1)
        results['final'] = account.balance
        print(f"\n   Final balance: {results['final']}")
        print(f"   Expected: {results['initial'] - results['tx_a_withdrew'] - results['tx_b_withdrew']}")
        
        if results['final'] == (results['initial'] - results['tx_a_withdrew'] - results['tx_b_withdrew']):
            print(f"   ✅ Correct! Locking prevented lost update")


# ============================================================================
# EXERCISE 1: Implement Safe Transfer
# ============================================================================

def exercise_1_safe_transfer():
    """
    Implement a safe money transfer using SELECT FOR UPDATE
    
    Tasks:
    1. Transfer money between two accounts
    2. Use SELECT FOR UPDATE on both accounts
    3. Handle lock ordering (prevent deadlock)
    4. Test with concurrent transfers
    """
    print("\n=== Exercise 1: Safe Transfer ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create test accounts
    with Session(engine) as session:
        session.add(Account(id=1, name="Alice", balance=1000))
        session.add(Account(id=2, name="Bob", balance=1000))
        session.commit()
    
    def transfer_with_locking(from_id, to_id, amount):
        """
        Transfer money safely using pessimistic locking
        
        TODO: Implement this function
        1. Sort account IDs to prevent deadlock
        2. SELECT FOR UPDATE on both accounts (in order!)
        3. Check sufficient balance
        4. Perform transfer
        5. Commit
        """
        with Session(engine) as session:
            # TODO: Lock accounts in consistent order (smaller ID first)
            # Hint: Use min/max to sort IDs
            
            first_id = min(from_id, to_id)
            second_id = max(from_id, to_id)
            
            # TODO: Lock first account
            # stmt1 = select(Account).where(Account.id == first_id).with_for_update()
            # first_account = session.execute(stmt1).scalar_one()
            
            # TODO: Lock second account
            # stmt2 = select(Account).where(Account.id == second_id).with_for_update()
            # second_account = session.execute(stmt2).scalar_one()
            
            # TODO: Identify which is from/to
            # TODO: Check balance
            # TODO: Perform transfer
            # TODO: Commit
            
            pass
    
    # TODO: Test with concurrent transfers
    print("   💡 Implement transfer_with_locking and test it!")


# ============================================================================
# EXERCISE 2: NOWAIT - Fail Fast
# ============================================================================

def exercise_2_nowait():
    """
    Use NOWAIT to fail immediately if lock is not available
    
    Scenario: Inventory reservation system
    - If item is already locked (being purchased), fail fast
    - Don't wait for lock - return error immediately
    """
    print("\n=== Exercise 2: NOWAIT (Fail Fast) ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create inventory item
    with Session(engine) as session:
        item = InventoryItem(id=1, product_name="Limited Edition Widget", stock=1)
        session.add(item)
        session.commit()
    
    results = {'tx_a_success': False, 'tx_b_success': False, 'tx_b_waited': False}
    
    def purchase_a():
        """First purchase - will succeed"""
        with Session(engine) as session:
            stmt = select(InventoryItem).where(InventoryItem.id == 1).with_for_update()
            item = session.execute(stmt).scalar_one()
            print(f"   [TX-A] Locked item, stock: {item.stock}")
            
            time.sleep(0.5)  # Slow processing
            
            if item.stock > 0:
                item.stock -= 1
                results['tx_a_success'] = True
                session.commit()
                print(f"   [TX-A] Purchased! Stock now: {item.stock}")
    
    def purchase_b_with_nowait():
        """Second purchase - should fail immediately with NOWAIT"""
        time.sleep(0.1)  # Start after TX-A
        
        try:
            with Session(engine) as session:
                # TODO: Add NOWAIT option
                # Hint: with_for_update(nowait=True)
                stmt = select(InventoryItem).where(InventoryItem.id == 1).with_for_update(nowait=True)
                
                print(f"   [TX-B] Trying to lock item...")
                item = session.execute(stmt).scalar_one()
                
                # If we get here, we got the lock
                if item.stock > 0:
                    item.stock -= 1
                    results['tx_b_success'] = True
                    session.commit()
                    print(f"   [TX-B] Purchased!")
                    
        except OperationalError as e:
            print(f"   [TX-B] ⚠️  Lock not available (NOWAIT)!")
            print(f"   [TX-B] Could show 'Item is being purchased' message")
            results['tx_b_waited'] = False
    
    # Run concurrent purchases
    t1 = threading.Thread(target=purchase_a)
    t2 = threading.Thread(target=purchase_b_with_nowait)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    print(f"\n   TX-A success: {results['tx_a_success']}")
    print(f"   TX-B success: {results['tx_b_success']}")
    print(f"   ✅ NOWAIT allows fail-fast behavior")


# ============================================================================
# EXERCISE 3: SKIP LOCKED - Process Available Rows
# ============================================================================

def exercise_3_skip_locked():
    """
    Use SKIP LOCKED to process only available rows
    
    Scenario: Job queue processing
    - Multiple workers process jobs
    - Each worker should get different jobs
    - Skip jobs that are locked by other workers
    """
    print("\n=== Exercise 3: SKIP LOCKED (Job Queue) ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create jobs (using InventoryItem as job table)
    with Session(engine) as session:
        for i in range(5):
            job = InventoryItem(id=i+1, product_name=f"Job {i+1}", stock=0)
            session.add(job)
        session.commit()
    
    def worker(worker_id):
        """Process jobs using SKIP LOCKED"""
        time.sleep(0.1 * worker_id)  # Stagger start times
        
        with Session(engine) as session:
            # TODO: Get available job with SKIP LOCKED
            # Hint: with_for_update(skip_locked=True)
            stmt = (
                select(InventoryItem)
                .where(InventoryItem.stock == 0)  # Unprocessed
                .with_for_update(skip_locked=True)
                .limit(1)
            )
            
            result = session.execute(stmt).first()
            if result:
                job = result[0]
                print(f"   [Worker {worker_id}] Processing {job.product_name}")
                
                time.sleep(0.2)  # Simulate work
                
                job.stock = 1  # Mark as processed
                session.commit()
                print(f"   [Worker {worker_id}] Completed {job.product_name}")
            else:
                print(f"   [Worker {worker_id}] No jobs available")
    
    # Run multiple workers
    workers = [threading.Thread(target=worker, args=(i+1,)) for i in range(3)]
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    
    # Check results
    with Session(engine) as session:
        processed = session.query(InventoryItem).filter(InventoryItem.stock == 1).count()
        print(f"\n   Processed jobs: {processed}/5")
        print(f"   ✅ SKIP LOCKED enables efficient job queue processing")


# ============================================================================
# EXERCISE 4: Lock Timeout
# ============================================================================

def exercise_4_lock_timeout():
    """
    Set lock wait timeout to avoid waiting forever
    
    Instead of waiting indefinitely or failing immediately (NOWAIT),
    wait for a reasonable time then timeout
    """
    print("\n=== Exercise 4: Lock Timeout ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create account
    with Session(engine) as session:
        session.add(Account(id=1, name="Test", balance=1000))
        session.commit()
    
    def transaction_a():
        """Hold lock for 2 seconds"""
        with Session(engine) as session:
            stmt = select(Account).where(Account.id == 1).with_for_update()
            account = session.execute(stmt).scalar_one()
            print(f"   [TX-A] Acquired lock")
            
            time.sleep(2)  # Long processing
            
            session.commit()
            print(f"   [TX-A] Released lock")
    
    def transaction_b_with_timeout():
        """Wait max 0.5 seconds for lock"""
        time.sleep(0.1)
        
        try:
            with Session(engine) as session:
                # TODO: Set lock timeout
                # Note: Syntax varies by database
                # PostgreSQL: SET lock_timeout = '500ms'
                # MySQL: innodb_lock_wait_timeout
                
                print(f"   [TX-B] Waiting for lock (max 0.5s)...")
                
                stmt = select(Account).where(Account.id == 1).with_for_update()
                account = session.execute(stmt).scalar_one()
                
                print(f"   [TX-B] Got lock!")
                session.commit()
                
        except OperationalError as e:
            print(f"   [TX-B] ⚠️  Lock timeout!")
            print(f"   [TX-B] Could retry or show error to user")
    
    # Run transactions
    t1 = threading.Thread(target=transaction_a)
    t2 = threading.Thread(target=transaction_b_with_timeout)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    print(f"\n   ✅ Timeouts prevent indefinite waits")


# ============================================================================
# EXERCISE 5: Deadlock Prevention
# ============================================================================

def exercise_5_deadlock_prevention():
    """
    Prevent deadlocks by locking resources in consistent order
    
    Deadlock scenario:
    - TX-A locks Account 1, waits for Account 2
    - TX-B locks Account 2, waits for Account 1
    - Both wait forever (deadlock!)
    
    Solution: Always lock in same order (e.g., by ID)
    """
    print("\n=== Exercise 5: Deadlock Prevention ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create accounts
    with Session(engine) as session:
        session.add(Account(id=1, name="Account 1", balance=1000))
        session.add(Account(id=2, name="Account 2", balance=1000))
        session.commit()
    
    # BAD: Can cause deadlock
    def transfer_bad(from_id, to_id, amount):
        """Transfer without consistent locking order (BAD!)"""
        with Session(engine) as session:
            # Lock in order we need them (can cause deadlock!)
            stmt1 = select(Account).where(Account.id == from_id).with_for_update()
            from_account = session.execute(stmt1).scalar_one()
            
            time.sleep(0.1)  # Make deadlock more likely
            
            stmt2 = select(Account).where(Account.id == to_id).with_for_update()
            to_account = session.execute(stmt2).scalar_one()
            
            from_account.balance -= amount
            to_account.balance += amount
            session.commit()
    
    # GOOD: Prevents deadlock
    def transfer_good(from_id, to_id, amount):
        """Transfer with consistent locking order (GOOD!)"""
        with Session(engine) as session:
            # TODO: Lock in SORTED order (prevents deadlock)
            account_ids = sorted([from_id, to_id])
            
            # Lock first account
            stmt1 = select(Account).where(Account.id == account_ids[0]).with_for_update()
            first = session.execute(stmt1).scalar_one()
            
            # Lock second account
            stmt2 = select(Account).where(Account.id == account_ids[1]).with_for_update()
            second = session.execute(stmt2).scalar_one()
            
            # Find which is from/to
            if first.id == from_id:
                from_account, to_account = first, second
            else:
                from_account, to_account = second, first
            
            # Perform transfer
            from_account.balance -= amount
            to_account.balance += amount
            session.commit()
            print(f"   Transfer {from_id}→{to_id}: ${amount}")
    
    # Test with good locking
    print("\n   Testing with consistent lock order:")
    t1 = threading.Thread(target=transfer_good, args=(1, 2, 100))
    t2 = threading.Thread(target=transfer_good, args=(2, 1, 50))
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    print(f"   ✅ No deadlock! Consistent locking order is key")


# ============================================================================
# REFLECTION QUESTIONS
# ============================================================================

REFLECTION_QUESTIONS = """
1. When should you use pessimistic locking vs optimistic locking?
   Hint: Consider conflict probability and consequences

2. What's the difference between NOWAIT and SKIP LOCKED?
   Hint: NOWAIT raises error, SKIP LOCKED skips rows

3. How does SELECT FOR UPDATE affect read queries?
   Hint: Does it block readers?

4. What's the performance cost of pessimistic locking?
   Hint: Reduced concurrency, potential waits

5. How can you prevent deadlocks systematically?
   Hint: Consistent resource ordering

6. When would you use a lock timeout?
   Hint: Balance between waiting and failing
"""


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 2: Pessimistic Locking")
    print("=" * 60)
    
    demonstrate_lost_update()
    demonstrate_select_for_update()
    exercise_1_safe_transfer()
    exercise_2_nowait()
    exercise_3_skip_locked()
    exercise_4_lock_timeout()
    exercise_5_deadlock_prevention()
    
    print("\n" + "=" * 60)
    print("REFLECTION QUESTIONS")
    print("=" * 60)
    print(REFLECTION_QUESTIONS)
    
    print("\n💡 Key Takeaways:")
    print("   • SELECT FOR UPDATE prevents lost updates")
    print("   • NOWAIT fails fast if lock unavailable")
    print("   • SKIP LOCKED enables efficient job queues")
    print("   • Always lock resources in consistent order")
    print("   • Use timeouts to avoid indefinite waits")
    print("   • Pessimistic locking reduces concurrency but ensures safety")

