# Project 3: Banking and Transaction System

**Duration**: 90-120 minutes  
**Difficulty**: Advanced

## 📋 Project Overview

Build a production-grade banking system with multiple account types, transfers, transaction history, and robust concurrency control. This is the most challenging project, focusing heavily on ACID properties and concurrent access.

## 🎯 Learning Objectives

- Master transaction management
- Implement pessimistic locking
- Handle concurrent operations safely
- Implement audit trails
- Apply complex business rules
- Prevent deadlocks

## 📐 Requirements

### Functional Requirements

1. **Account Management**
   - Create accounts (Checking, Savings, Credit)
   - Support multiple accounts per user
   - Account status (ACTIVE, FROZEN, CLOSED)
   - Overdraft protection for checking accounts
   - Credit limits for credit accounts

2. **Transaction Operations**
   - Deposits
   - Withdrawals
   - Transfers between accounts
   - External transfers (ACH)
   - Scheduled transfers

3. **Interest Calculation**
   - Daily interest for savings accounts
   - Monthly interest posting
   - Different rates for different balance tiers

4. **Transaction History**
   - Complete audit trail
   - Transaction categories
   - Search and filter
   - Export statements

5. **Security**
   - Transaction limits
   - Fraud detection patterns
   - Account freezing
   - Transaction reversal

### Technical Requirements

1. **ACID Compliance**
   - All transfers must be atomic
   - Balances must remain consistent
   - Handle concurrent transactions safely
   - No lost updates

2. **Concurrency Control**
   - Prevent race conditions
   - Avoid deadlocks
   - Handle high transaction volume

3. **Performance**
   - Fast transaction processing
   - Efficient balance queries
   - Optimized reporting queries

## 🗂️ Database Schema Design

### Tables to Implement

#### 1. Users
- id (PK)
- email (unique)
- phone (unique)
- first_name
- last_name
- date_of_birth
- ssn_hash (encrypted)
- created_at
- kyc_verified

#### 2. Accounts
- id (PK)
- user_id (FK)
- account_number (unique)
- account_type (CHECKING, SAVINGS, CREDIT)
- status (ACTIVE, FROZEN, CLOSED)
- balance (current balance)
- available_balance (balance minus pending transactions)
- currency
- overdraft_limit (for checking)
- credit_limit (for credit cards)
- interest_rate
- opened_at
- closed_at

#### 3. Transactions
- id (PK)
- transaction_type (DEPOSIT, WITHDRAWAL, TRANSFER, INTEREST, FEE)
- from_account_id (FK, nullable)
- to_account_id (FK, nullable)
- amount
- balance_after (snapshot of balance after transaction)
- description
- reference_number (unique)
- status (PENDING, COMPLETED, FAILED, REVERSED)
- created_at
- processed_at

#### 4. TransferRequests (for scheduled/pending transfers)
- id (PK)
- from_account_id (FK)
- to_account_id (FK)
- amount
- scheduled_date
- status (SCHEDULED, PROCESSING, COMPLETED, CANCELLED)
- created_at

#### 5. AccountLimits
- id (PK)
- account_id (FK)
- daily_withdrawal_limit
- daily_transfer_limit
- per_transaction_limit
- remaining_daily_withdrawal
- remaining_daily_transfer
- last_reset_date

#### 6. AuditLog
- id (PK)
- user_id (FK)
- action
- entity_type
- entity_id
- old_values (JSON)
- new_values (JSON)
- ip_address
- timestamp

## 💻 Implementation Tasks

### Task 1: Define Models (25 min)

Create models with proper constraints:
- Balance must be >= -overdraft_limit
- Credit balance must be <= credit_limit
- Transaction amounts must be positive
- Status transitions must be valid

**File**: `models.py`

### Task 2: Implement Account Service (20 min)

```python
class AccountService:
    def create_account(user_id, account_type, initial_deposit=0)
    def get_balance(account_id)
    def get_available_balance(account_id)
    def freeze_account(account_id, reason)
    def close_account(account_id)
    def get_account_statement(account_id, start_date, end_date)
```

**File**: `account_service.py`

### Task 3: Implement Transaction Service (35 min)

This is the core of the system - must be bulletproof!

```python
class TransactionService:
    def deposit(account_id, amount, description):
        """
        Deposit money into account
        - Validate amount > 0
        - Update balance
        - Create transaction record
        - Must be atomic
        """
    
    def withdraw(account_id, amount, description):
        """
        Withdraw money from account
        - Check sufficient funds (including overdraft)
        - Check daily limits
        - Update balance
        - Create transaction record
        - Must be atomic
        """
    
    def transfer(from_account_id, to_account_id, amount, description):
        """
        Transfer between accounts
        - Must be atomic (both accounts updated together)
        - Lock accounts in consistent order (prevent deadlocks)
        - Validate balances and limits
        - Create transaction records
        - Handle errors with proper rollback
        """
        # CRITICAL: Must use SELECT FOR UPDATE
        # Lock in consistent order: lower account_id first
    
    def reverse_transaction(transaction_id, reason):
        """
        Reverse a completed transaction
        - Create offsetting transaction
        - Update balances
        - Maintain audit trail
        """
```

**File**: `transaction_service.py`

### Task 4: Implement Interest Service (20 min)

```python
class InterestService:
    def calculate_daily_interest(account_id):
        """Calculate interest for one day"""
    
    def post_monthly_interest():
        """Post interest to all eligible accounts"""
    
    def get_interest_rate_tier(balance):
        """Determine interest rate based on balance"""
```

**File**: `interest_service.py`

### Task 5: Implement Concurrency Tests (20 min)

Write tests that verify concurrent operations work correctly:

```python
def test_concurrent_transfers():
    """
    Test scenario:
    - Account A has $1000
    - Thread 1: Transfer $600 from A to B
    - Thread 2: Transfer $600 from A to C (simultaneously)
    - One should succeed, one should fail (insufficient funds)
    - Total money in system must remain constant
    """

def test_deadlock_prevention():
    """
    Test scenario:
    - Thread 1: Transfer from Account A to Account B
    - Thread 2: Transfer from Account B to Account A (simultaneously)
    - Should not deadlock (thanks to consistent locking order)
    - Both should complete
    """
```

**File**: `test_concurrency.py`

## 🧪 Critical Test Scenarios

### Scenario 1: Basic Transfer
```python
# Account A: $1000
# Account B: $500
# Transfer $200 from A to B
# Result: A = $800, B = $700
# Transaction history recorded for both
```

### Scenario 2: Insufficient Funds
```python
# Account A: $100
# Attempt to transfer $200
# Should fail with appropriate error
# Balance should remain $100
# No transaction record created
```

### Scenario 3: Concurrent Transfers (Critical!)
```python
# Account A: $1000
# Thread 1: Transfer $800 from A to B
# Thread 2: Transfer $800 from A to C
# Only one should succeed
# Total money = $1000 + B + C should remain constant
```

### Scenario 4: Deadlock Prevention
```python
# Thread 1: Transfer from Account 1 to Account 2
# Thread 2: Transfer from Account 2 to Account 1
# Both running simultaneously
# Should not deadlock
# Both should complete successfully
```

### Scenario 5: Overdraft Protection
```python
# Checking account: $100, overdraft limit: $500
# Withdraw $400
# Should succeed (balance = -$300)
# Withdraw another $300
# Should fail (would exceed overdraft limit)
```

## 🚀 Starter Code

**File**: `main.py`

```python
"""
Banking and Transaction System
The most challenging project - requires careful handling of concurrency!
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, CheckConstraint, Enum
from sqlalchemy.orm import declarative_base, Session, relationship
from sqlalchemy import select
from datetime import datetime
import enum
import threading
import uuid

Base = declarative_base()

class AccountType(enum.Enum):
    CHECKING = "CHECKING"
    SAVINGS = "SAVINGS"
    CREDIT = "CREDIT"

class AccountStatus(enum.Enum):
    ACTIVE = "ACTIVE"
    FROZEN = "FROZEN"
    CLOSED = "CLOSED"

class TransactionType(enum.Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSFER = "TRANSFER"
    INTEREST = "INTEREST"
    FEE = "FEE"

class TransactionStatus(enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REVERSED = "REVERSED"

# TODO: Define your models

class TransactionService:
    def __init__(self, session):
        self.session = session
    
    def transfer(self, from_account_id, to_account_id, amount, description=""):
        """
        The most critical method in the system!
        Must handle concurrent access safely.
        """
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        if from_account_id == to_account_id:
            raise ValueError("Cannot transfer to same account")
        
        # CRITICAL: Lock accounts in consistent order to prevent deadlocks
        account_ids = sorted([from_account_id, to_account_id])
        
        try:
            # Lock both accounts
            accounts = self.session.execute(
                select(Account)
                .where(Account.id.in_(account_ids))
                .with_for_update()  # SELECT FOR UPDATE
            ).scalars().all()
            
            # TODO: Complete the transfer logic
            # - Validate accounts exist and are active
            # - Check sufficient funds (including overdraft)
            # - Update both balances
            # - Create transaction records
            # - Commit
            
            pass
        
        except Exception as e:
            self.session.rollback()
            raise

def test_concurrent_transfers():
    """Test that concurrent transfers work correctly"""
    # TODO: Implement comprehensive concurrency tests
    pass

def main():
    engine = create_engine('sqlite:///banking.db', echo=False)
    Base.metadata.create_all(engine)
    
    # TODO: Test your implementation

if __name__ == "__main__":
    main()
```

## ✅ Completion Checklist

- [ ] All models defined
- [ ] Deposit/withdrawal working
- [ ] Transfers are atomic
- [ ] Concurrent transfers handled safely
- [ ] Deadlock prevention working
- [ ] Overdraft protection working
- [ ] Transaction history complete
- [ ] Interest calculation working
- [ ] Audit trail implemented
- [ ] All tests passing

## 🎓 Reflection Questions

1. How did you prevent race conditions in concurrent transfers?
2. Why is locking accounts in a consistent order important?
3. What isolation level did you use and why?
4. How did you test for deadlocks?
5. What happens if the database crashes mid-transfer?
6. How would you scale this system to handle millions of transactions?

## 🌟 Extension Ideas

- Implement scheduled transfers
- Add fraud detection rules
- Generate monthly statements (PDF)
- Implement wire transfers with fees
- Add transaction categorization
- Implement budgeting features
- Add multi-currency support

---

**This is the ultimate test of your SQLAlchemy skills. Good luck! 🚀**

