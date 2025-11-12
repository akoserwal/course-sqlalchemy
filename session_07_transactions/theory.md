# Session 7: Theory - Transactions and ACID in Practice

## Introduction

Now that you understand ACID properties conceptually (Session 2) and can use SQLAlchemy ORM (Sessions 5-6), let's put it all together with practical transaction management patterns.

---

## 1. Transaction Management in SQLAlchemy

### Auto-Commit is DISABLED by Default

```python
session = Session(engine)
user = User(username='alice')
session.add(user)
# Changes are NOT in database yet!

session.commit()  # NOW it's saved
```

### Basic Transaction Pattern

```python
try:
    session.add(User(username='alice'))
    session.add(Order(user_id=1, total=100))
    session.commit()  # Both or neither
except Exception as e:
    session.rollback()  # Undo both
    raise
finally:
    session.close()
```

### Context Manager (Best Practice)

```python
with Session(engine) as session:
    try:
        session.add(User(username='alice'))
        session.add(Order(user_id=1, total=100))
        session.commit()
    except:
        session.rollback()
        raise
# Automatically closes
```

---

## 2. Isolation Levels

### Setting Isolation Level

```python
# On engine
engine = create_engine(
    'postgresql://localhost/mydb',
    isolation_level='SERIALIZABLE'
)

# Per connection
with engine.connect().execution_options(
    isolation_level='READ COMMITTED'
) as conn:
    # Work with this isolation level
    pass
```

### Isolation Levels in Practice

#### READ COMMITTED (Default for most DBs)

```python
# Transaction A
with Session(engine) as session:
    user = session.query(User).filter_by(id=1).first()
    print(user.balance)  # 1000
    
    # Meanwhile, Transaction B commits a change
    
    user = session.query(User).filter_by(id=1).first()
    print(user.balance)  # Might be different now!
```

#### REPEATABLE READ

```python
# PostgreSQL default
engine = create_engine('postgresql://...', isolation_level='REPEATABLE READ')

with Session(engine) as session:
    user = session.query(User).filter_by(id=1).first()
    print(user.balance)  # 1000
    
    # Even if another transaction commits changes...
    
    user = session.query(User).filter_by(id=1).first()
    print(user.balance)  # Still 1000 (repeatable read)
```

#### SERIALIZABLE (Strongest)

```python
engine = create_engine('postgresql://...', isolation_level='SERIALIZABLE')

# Transactions appear to run one after another
# May cause more conflicts/retries
```

---

## 3. Handling Concurrent Access

```
Concurrency Control Strategies:

┌──────────────────────────────────────────────────────┐
│                                                      │
│  OPTIMISTIC LOCKING                                  │
│  ───────────────────                                 │
│  Assume: Conflicts are RARE                          │
│  Strategy: Check version before update               │
│  Performance: HIGH (no locks)                        │
│  Use when: Low contention                            │
│                                                      │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐         │
│  │ Read    │───▶│ Modify  │───▶│ Update  │         │
│  │ + Ver   │    │ Data    │    │ if Ver  │         │
│  └─────────┘    └─────────┘    │ matches │         │
│                                 └─────────┘         │
│                                                      │
└──────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────┐
│                                                      │
│  PESSIMISTIC LOCKING                                 │
│  ────────────────────                                │
│  Assume: Conflicts are COMMON                        │
│  Strategy: Lock rows before modifying                │
│  Performance: LOWER (holds locks)                    │
│  Use when: High contention                           │
│                                                      │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐         │
│  │ Lock    │───▶│ Modify  │───▶│ Commit  │         │
│  │ Rows    │    │ Data    │    │ & Release│        │
│  │ (Wait)  │    │         │    │ Locks   │         │
│  └─────────┘    └─────────┘    └─────────┘         │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### Optimistic Locking (Version Column)

```python
class Account(Base):
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True)
    balance = Column(Float)
    version = Column(Integer, default=1)

# Transfer with optimistic locking
def transfer(session, from_id, to_id, amount):
    from_account = session.query(Account).filter_by(id=from_id).first()
    old_version = from_account.version
    
    # Make changes
    from_account.balance -= amount
    from_account.version += 1
    
    # Update only if version hasn't changed
    rows = session.query(Account)\
        .filter(Account.id == from_id, Account.version == old_version)\
        .update({
            'balance': from_account.balance,
            'version': from_account.version
        })
    
    if rows == 0:
        raise ConcurrentModificationError("Account was modified by another transaction")
    
    # Update destination account
    to_account = session.query(Account).filter_by(id=to_id).first()
    to_account.balance += amount
    to_account.version += 1
    
    session.commit()
```

### Pessimistic Locking (SELECT FOR UPDATE)

```python
from sqlalchemy import select

def transfer(session, from_id, to_id, amount):
    # Lock both accounts (prevent other transactions from reading)
    accounts = session.execute(
        select(Account)
        .where(Account.id.in_([from_id, to_id]))
        .with_for_update()  # SELECT ... FOR UPDATE
    ).scalars().all()
    
    from_account = next(a for a in accounts if a.id == from_id)
    to_account = next(a for a in accounts if a.id == to_id)
    
    # Now we have exclusive locks - safe to modify
    if from_account.balance < amount:
        raise InsufficientFundsError()
    
    from_account.balance -= amount
    to_account.balance += amount
    
    session.commit()  # Locks released
```

### Deadlock Prevention

```
Deadlock Example:

Time  Transaction A                Transaction B
────  ─────────────────────────    ─────────────────────────
T1    LOCK Account 1               LOCK Account 2
T2    (wants Account 2...)         (wants Account 1...)
T3    ⏳ WAITING...                ⏳ WAITING...
T4    💀 DEADLOCK! 💀             💀 DEADLOCK! 💀


Solution: Always lock in same order!

Time  Transaction A                Transaction B
────  ─────────────────────────    ─────────────────────────
T1    LOCK Account 1               LOCK Account 1
T2    LOCK Account 2               ⏳ Waiting for Account 1
T3    Process...                   
T4    COMMIT (release locks)       
T5                                 LOCK Account 1 ✅
T6                                 LOCK Account 2 ✅
T7                                 Process & COMMIT ✅

Key: Sort IDs before locking!
```

```python
def transfer(session, from_id, to_id, amount):
    # CRITICAL: Always lock in same order!
    account_ids = sorted([from_id, to_id])
    
    accounts = session.execute(
        select(Account)
        .where(Account.id.in_(account_ids))
        .order_by(Account.id)  # Consistent order
        .with_for_update()
    ).scalars().all()
    
    # Now safe from deadlocks
    from_account = next(a for a in accounts if a.id == from_id)
    to_account = next(a for a in accounts if a.id == to_id)
    
    from_account.balance -= amount
    to_account.balance += amount
    
    session.commit()
```

---

## 4. Retry Logic for Conflicts

### Handling Serialization Failures

```python
from sqlalchemy.exc import OperationalError
import time

def retry_on_conflict(func, max_attempts=3):
    """Retry transaction on serialization failure"""
    for attempt in range(max_attempts):
        try:
            return func()
        except OperationalError as e:
            if 'deadlock' in str(e).lower() or 'serialization' in str(e).lower():
                if attempt < max_attempts - 1:
                    time.sleep(0.1 * (2 ** attempt))  # Exponential backoff
                    continue
            raise
    raise MaxRetriesExceeded()

# Usage
def do_transfer():
    with Session(engine) as session:
        transfer(session, from_id=1, to_id=2, amount=100)

retry_on_conflict(do_transfer)
```

---

## 5. Savepoints (Nested Transactions)

### Using Savepoints

```python
with Session(engine) as session:
    # Main transaction
    user = User(username='alice')
    session.add(user)
    session.flush()  # Get user.id
    
    # Create savepoint
    savepoint = session.begin_nested()
    
    try:
        # Risky operation
        order = Order(user_id=user.id, total=1000000)
        session.add(order)
        session.flush()
        
        # Check something
        if order.total > user.credit_limit:
            raise CreditLimitExceeded()
        
        savepoint.commit()
    except CreditLimitExceeded:
        # Rollback only to savepoint
        savepoint.rollback()
        # User still exists, but order doesn't
    
    session.commit()  # Commit main transaction
```

---

## 6. Common Transaction Patterns

### Pattern 1: Unit of Work

```python
def create_order(user_id, items):
    """Create order with line items (all or nothing)"""
    with Session(engine) as session:
        try:
            # Create order
            order = Order(user_id=user_id, status='pending')
            session.add(order)
            session.flush()  # Get order.id
            
            # Create line items
            for item in items:
                line_item = OrderItem(
                    order_id=order.id,
                    product_id=item['product_id'],
                    quantity=item['quantity']
                )
                session.add(line_item)
                
                # Update inventory
                product = session.get(Product, item['product_id'])
                product.stock -= item['quantity']
            
            session.commit()  # All operations succeed together
            return order.id
        except:
            session.rollback()  # All operations fail together
            raise
```

### Pattern 2: Two-Phase Commit

```python
def transfer_with_validation(from_id, to_id, amount):
    """Transfer with pre-flight validation"""
    with Session(engine) as session:
        # Phase 1: Validate
        from_account = session.get(Account, from_id)
        to_account = session.get(Account, to_id)
        
        if not from_account or not to_account:
            raise AccountNotFound()
        
        if from_account.balance < amount:
            raise InsufficientFunds()
        
        if from_account.is_frozen or to_account.is_frozen:
            raise AccountFrozen()
        
        # Phase 2: Execute
        from_account.balance -= amount
        to_account.balance += amount
        
        # Log transaction
        log = TransactionLog(
            from_account=from_id,
            to_account=to_id,
            amount=amount
        )
        session.add(log)
        
        session.commit()
```

### Pattern 3: Compensating Transactions

```python
def refund_order(order_id):
    """Refund an order (reverse previous transaction)"""
    with Session(engine) as session:
        order = session.get(Order, order_id)
        
        # Reverse payment
        payment = Payment(
            order_id=order.id,
            amount=-order.total,  # Negative!
            type='refund'
        )
        session.add(payment)
        
        # Restore inventory
        for item in order.items:
            product = session.get(Product, item.product_id)
            product.stock += item.quantity
        
        # Update order status
        order.status = 'refunded'
        
        session.commit()
```

---

## 7. ACID vs BASE in Practice and Idempotency

### Where to use ACID vs BASE
- Use full transactions (ACID) for correctness-critical updates (money movement, inventory, identity, authorization). Prefer SERIALIZABLE (with retries) or explicit locking for high-integrity operations.
- Use BASE patterns for non-critical, read-heavy paths (caches, feeds, analytics) where stale reads are acceptable and you want high availability.

### Exactly-once without XA (idempotency table)
Make message processing idempotent by recording processed message IDs inside the same database transaction.

```sql
-- Table to track processed messages
CREATE TABLE IF NOT EXISTS processed_messages (
  message_id TEXT PRIMARY KEY,
  processed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

```python
from sqlalchemy import insert

def process_message(msg_id: str, handle):
    with Session(engine) as session:
        # Claim message idempotently (no-op if already processed)
        res = session.execute(
            insert(text('processed_messages'))
            .values(message_id=msg_id)
            .on_conflict_do_nothing(index_elements=['message_id'])
        )
        if res.rowcount == 0:
            session.rollback()
            return  # already processed

        handle(session)  # do work in same transaction
        session.commit()
```

This yields exactly-once effects without XA across heterogeneous systems.

---

## 8. Error Handling

### Handling Specific Errors

```python
from sqlalchemy.exc import IntegrityError, OperationalError

def create_user(username, email):
    try:
        with Session(engine) as session:
            user = User(username=username, email=email)
            session.add(user)
            session.commit()
            return user
    except IntegrityError as e:
        # Unique constraint violated
        if 'username' in str(e):
            raise UsernameAlreadyExists()
        elif 'email' in str(e):
            raise EmailAlreadyExists()
        else:
            raise
    except OperationalError as e:
        # Database connection error
        raise DatabaseUnavailable()
```

---

## 💡 Key Takeaways

1. **Always use transactions** for multi-step operations
2. **Choose isolation level** based on your needs
3. **Pessimistic locking** for high-conflict scenarios
4. **Optimistic locking** for low-conflict scenarios
5. **Prevent deadlocks** with consistent lock ordering
6. **Retry logic** for transient failures
7. **Savepoints** for partial rollback

---

## 🎯 Next Steps

Practice with the exercises:
1. [Exercise 1: Transaction Patterns](exercises/ex1_transaction_patterns.py)
2. [Exercise 2: Isolation Levels](exercises/ex2_isolation_levels.py)
3. [Exercise 3: Handling Conflicts](exercises/ex3_handling_conflicts.py)
4. [Exercise 4: Savepoints](exercises/ex4_savepoints.py)
5. [Project: Payment System](exercises/project_payment_system.py)

