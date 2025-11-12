"""
Challenge Exercise: Complete Banking System
Duration: 25 minutes
Difficulty: Advanced

OBJECTIVE:
Build a banking system that demonstrates ALL ACID properties:
- Atomicity: Transfers are all-or-nothing
- Consistency: Account balances never go negative
- Isolation: Concurrent transfers don't interfere
- Durability: Committed transfers are permanent

REQUIREMENTS:
1. Support account creation
2. Support deposits
3. Support withdrawals
4. Support transfers between accounts
5. Handle concurrent operations safely
6. Maintain transaction history
7. Enforce business rules
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, CheckConstraint
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.exc import IntegrityError, OperationalError
from datetime import datetime
import threading
import time

Base = declarative_base()


class Account(Base):
    """Bank account with balance constraint"""
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True)
    owner_name = Column(String, nullable=False)
    balance = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # TODO: Add CHECK constraint - balance must be >= 0
    # Hint: __table_args__ = (CheckConstraint('balance >= 0', name='positive_balance'),)


class Transaction(Base):
    """Transaction history for audit trail"""
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True)
    from_account_id = Column(Integer)
    to_account_id = Column(Integer)
    amount = Column(Float, nullable=False)
    transaction_type = Column(String, nullable=False)  # DEPOSIT, WITHDRAWAL, TRANSFER
    timestamp = Column(DateTime, default=datetime.utcnow)
    description = Column(String)


class BankingSystem:
    """Main banking system implementation"""
    
    def __init__(self, engine):
        self.engine = engine
    
    def create_account(self, owner_name, initial_balance=0.0):
        """
        Task 1: Create a new account
        
        VALIDATION:
        - Owner name cannot be empty
        - Initial balance must be >= 0
        """
        # TODO: Implement
        pass
    
    def deposit(self, account_id, amount):
        """
        Task 2: Deposit money into account
        
        REQUIREMENTS:
        - Amount must be positive
        - Record transaction for audit trail
        - Must be atomic
        """
        # TODO: Implement
        # Hint: 
        # with Session(self.engine) as session:
        #     account = session.get(Account, account_id)
        #     # Update balance
        #     # Create transaction record
        #     session.commit()
        pass
    
    def withdraw(self, account_id, amount):
        """
        Task 3: Withdraw money from account
        
        REQUIREMENTS:
        - Amount must be positive
        - Account must have sufficient balance
        - Record transaction
        - Must be atomic
        """
        # TODO: Implement
        pass
    
    def transfer(self, from_account_id, to_account_id, amount):
        """
        Task 4: Transfer money between accounts
        
        REQUIREMENTS:
        - Must be atomic (both accounts updated together)
        - Source account must have sufficient balance
        - Amount must be positive
        - Record transaction
        - Must handle concurrent transfers safely
        
        HINTS:
        - Use SELECT FOR UPDATE to lock accounts
        - Lock in consistent order to avoid deadlocks (e.g., lower ID first)
        """
        # TODO: Implement
        # Hint for proper locking:
        # from sqlalchemy import select
        # 
        # with Session(self.engine) as session:
        #     # Lock both accounts in consistent order
        #     ids = sorted([from_account_id, to_account_id])
        #     accounts = session.execute(
        #         select(Account)
        #         .where(Account.id.in_(ids))
        #         .with_for_update()
        #     ).scalars().all()
        #     
        #     from_account = next(a for a in accounts if a.id == from_account_id)
        #     to_account = next(a for a in accounts if a.id == to_account_id)
        #     
        #     # Validate and perform transfer
        #     ...
        pass
    
    def get_balance(self, account_id):
        """
        Task 5: Get current account balance
        """
        # TODO: Implement
        pass
    
    def get_transaction_history(self, account_id):
        """
        Task 6: Get transaction history for an account
        """
        # TODO: Implement
        pass


def test_basic_operations():
    """Test basic banking operations"""
    print("\n" + "=" * 60)
    print("Test 1: Basic Operations")
    print("=" * 60)
    
    engine = create_engine('sqlite:///banking_system.db', echo=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    bank = BankingSystem(engine)
    
    # TODO: Test account creation
    # TODO: Test deposit
    # TODO: Test withdrawal
    # TODO: Test transfer
    # TODO: Verify balances
    
    print("✅ Basic operations test complete")


def test_consistency():
    """Test that business rules are enforced"""
    print("\n" + "=" * 60)
    print("Test 2: Consistency (Business Rules)")
    print("=" * 60)
    
    engine = create_engine('sqlite:///banking_system.db', echo=False)
    bank = BankingSystem(engine)
    
    # TODO: Test negative balance prevention
    # TODO: Test negative amount prevention
    # TODO: Test insufficient funds handling
    
    print("✅ Consistency test complete")


def test_concurrent_transfers():
    """Test that concurrent transfers work correctly"""
    print("\n" + "=" * 60)
    print("Test 3: Isolation (Concurrent Transfers)")
    print("=" * 60)
    
    engine = create_engine('sqlite:///banking_system.db', echo=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    bank = BankingSystem(engine)
    
    # Create test accounts
    # TODO: Create accounts A, B, C with $1000 each
    
    # Run concurrent transfers
    # TODO: Start multiple threads doing transfers
    # Example:
    # Thread 1: Transfer $100 from A to B
    # Thread 2: Transfer $100 from B to C
    # Thread 3: Transfer $100 from C to A
    # 
    # All threads run simultaneously
    # 
    # Verify that total money in system remains constant ($3000)
    
    print("✅ Concurrent transfers test complete")


def test_atomicity():
    """Test that failed transfers don't leave partial updates"""
    print("\n" + "=" * 60)
    print("Test 4: Atomicity (All or Nothing)")
    print("=" * 60)
    
    engine = create_engine('sqlite:///banking_system.db', echo=False)
    bank = BankingSystem(engine)
    
    # TODO: Create two accounts
    # TODO: Try to transfer more money than available
    # TODO: Verify that source account balance is unchanged
    
    print("✅ Atomicity test complete")


def bonus_test_durability():
    """
    Bonus: Test durability
    
    This is harder to test automatically, but the concept is:
    1. Perform a transaction and commit
    2. Simulate crash/restart
    3. Verify data is still there
    """
    print("\n" + "=" * 60)
    print("Bonus Test: Durability")
    print("=" * 60)
    
    # Step 1: Create data and commit
    engine = create_engine('sqlite:///banking_system.db')
    bank = BankingSystem(engine)
    # TODO: Create account and deposit money
    
    # Step 2: Close engine (simulating restart)
    engine.dispose()
    
    # Step 3: Create new engine and verify data exists
    new_engine = create_engine('sqlite:///banking_system.db')
    new_bank = BankingSystem(new_engine)
    # TODO: Verify the account and balance still exist
    
    print("✅ Durability test complete")


def main():
    """Run all tests"""
    print("=" * 60)
    print("Challenge: Complete Banking System")
    print("=" * 60)
    print("\n⚠️  This is a comprehensive challenge!")
    print("Complete each method in BankingSystem, then run the tests.\n")
    
    # Uncomment tests as you implement the features:
    # test_basic_operations()
    # test_consistency()
    # test_atomicity()
    # test_concurrent_transfers()
    # bonus_test_durability()
    
    print("\n" + "=" * 60)
    print("All Tests Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()


# REFLECTION QUESTIONS:
#
# Q1: How did you ensure atomicity in the transfer method?
# A: 
#
# Q2: What happens if two threads try to transfer from the same account simultaneously?
# A: 
#
# Q3: How does the CHECK constraint help maintain consistency?
# A: 
#
# Q4: What's the difference between flush() and commit() in terms of durability?
# A: 
#
# Q5: Why is it important to lock accounts in a consistent order?
# A: 

