# Session 2: Theory - ACID Properties Deep Dive

## Introduction

ACID is not just a buzzword - it's a fundamental contract that databases make with you. Understanding ACID deeply will help you write correct, reliable applications and debug tricky concurrency issues.

---

## 1. Atomicity: All or Nothing

### The Guarantee

**A transaction is indivisible** - either all operations succeed and changes are committed, or all operations fail and changes are rolled back.

### Real-World Analogy

Imagine buying a house:
1. Buyer pays money
2. Seller transfers ownership

If step 1 succeeds but step 2 fails, the buyer loses money without getting the house! Atomicity ensures both happen together or neither happens.

### Without Atomicity

```python
# BROKEN: Not atomic
def transfer_money(from_account, to_account, amount):
    # Step 1: Deduct from sender
    from_account.balance -= amount
    from_account.save()  # ⚠️ What if the process crashes here?
    
    # Step 2: Add to receiver
    to_account.balance += amount
    to_account.save()
```

**Problems**:
- Money disappears if crash happens between steps
- Power outage = lost data
- Exception in step 2 = inconsistent state

### With Atomicity (SQLAlchemy)

```python
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

def transfer_money(session: Session, from_id, to_id, amount):
    try:
        # All operations in one transaction
        from_account = session.get(Account, from_id)
        to_account = session.get(Account, to_id)
        
        from_account.balance -= amount
        to_account.balance += amount
        
        # Commit atomically - both succeed or both fail
        session.commit()
        return True
    except SQLAlchemyError:
        # Rollback on error - neither change persists
        session.rollback()
        return False
```

### Savepoints: Partial Rollback

Sometimes you want to rollback part of a transaction:

```python
with engine.begin() as conn:
    # Main transaction
    conn.execute(text("INSERT INTO orders (user_id, total) VALUES (1, 100)"))
    
    # Create savepoint
    savepoint = conn.begin_nested()
    
    try:
        # Risky operation
        conn.execute(text("UPDATE inventory SET stock = stock - 100 WHERE id = 1"))
        savepoint.commit()
    except:
        # Rollback to savepoint, but keep the order insert
        savepoint.rollback()
```

---

## 2. Consistency: Rules Are Never Broken

### The Guarantee

**Database moves from one valid state to another.** All constraints, triggers, and rules are maintained.

### Types of Consistency

#### 1. Database-Level Consistency (Constraints)

```sql
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY,
    balance REAL NOT NULL CHECK (balance >= 0),  -- Can't go negative
    email TEXT UNIQUE                             -- No duplicate emails
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)    -- Must reference real user
);
```

#### 2. Application-Level Consistency (Business Rules)

```python
class Order:
    def validate(self):
        # Business rule: Order total must match sum of line items
        calculated_total = sum(item.price * item.quantity 
                              for item in self.line_items)
        if abs(calculated_total - self.total) > 0.01:
            raise ValueError("Order total doesn't match line items")
        
        # Business rule: Can't order more than available stock
        for item in self.line_items:
            if item.quantity > item.product.stock:
                raise ValueError(f"Insufficient stock for {item.product.name}")
```

### Consistency Example: Double-Entry Bookkeeping

In accounting, every transaction has equal debits and credits:

```python
def record_transaction(session, amount, from_account, to_account):
    # Debit one account
    debit = Transaction(
        account_id=from_account.id,
        type='DEBIT',
        amount=amount
    )
    
    # Credit another account
    credit = Transaction(
        account_id=to_account.id,
        type='CREDIT',
        amount=amount
    )
    
    session.add_all([debit, credit])
    
    # Verify consistency before commit
    total_debits = session.query(func.sum(Transaction.amount))\
        .filter_by(type='DEBIT').scalar() or 0
    total_credits = session.query(func.sum(Transaction.amount))\
        .filter_by(type='CREDIT').scalar() or 0
    
    if abs(total_debits - total_credits) > 0.01:
        raise ValueError("Books don't balance!")
    
    session.commit()
```

---

## 3. Isolation: Transactions Don't Interfere

### The Guarantee

**Concurrent transactions execute as if they're running alone.** Each transaction sees a consistent view of data.

```
Timeline View of Concurrent Transactions:

Transaction A:          Transaction B:
│                       │
├─ BEGIN               ├─ BEGIN
│                       │
├─ READ balance        │
│  (sees $1000)        │
│                       ├─ READ balance
│                       │  (sees $1000)
├─ WITHDRAW $100       │
│                       │
│                       ├─ WITHDRAW $50
├─ COMMIT              │
│  (balance = $900)    │
│                       ├─ COMMIT
│                       │  (balance = $950) ❌ WRONG!
│                       │
▼                       ▼

Expected: $850 ($1000 - $100 - $50)
Actual:   $950 (lost update!)

Isolation prevents this! ✅
```

### Without Isolation: Race Conditions

```python
# Two users trying to book the last seat on a flight

# User A's code                  # User B's code
seat = get_seat(flight_id)       seat = get_seat(flight_id)
if seat.available > 0:           if seat.available > 0:
    seat.available -= 1              seat.available -= 1
    create_booking(user_a)           create_booking(user_b)
```

**Problem**: Both see `available = 1`, both book, now `available = -1`!

### Isolation Levels

Databases offer different isolation levels (trade-off between consistency and performance):

```
┌────────────────────────────────────────────────────────────────┐
│              Isolation Level Spectrum                          │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  Weaker ◄───────────────────────────────────────► Stronger    │
│  (Faster)                                        (Safer)       │
│                                                                │
│  READ          READ         REPEATABLE      SERIALIZABLE       │
│  UNCOMMITTED   COMMITTED    READ                               │
│                                                                │
│  ✅ Speed      ✅ Default   ✅ Consistent   ✅ Perfect         │
│  ❌ Unsafe     ⚠️  Issues    ⚠️  Phantoms   ❌ Slow            │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

| Level | Dirty Read | Non-Repeatable Read | Phantom Read | Description |
|-------|------------|---------------------|--------------|-------------|
| **READ UNCOMMITTED** | ✅ | ✅ | ✅ | See uncommitted changes from other transactions |
| **READ COMMITTED** | ❌ | ✅ | ✅ | Only see committed data (default in most DBs) |
| **REPEATABLE READ** | ❌ | ❌ | ✅ | Same read twice returns same results |
| **SERIALIZABLE** | ❌ | ❌ | ❌ | Strongest isolation, as if transactions run one-by-one |

### Concurrency Problems Explained

#### 1. Dirty Read
Reading uncommitted data from another transaction:

```
Time | Transaction A              | Transaction B
-----|----------------------------|------------------
1    | UPDATE accounts            |
     | SET balance = 500          |
     | WHERE id = 1               |
2    |                            | SELECT balance   
     |                            | FROM accounts    
     |                            | WHERE id = 1     
     |                            | -- Sees 500!     
3    | ROLLBACK                   |                  
     | (balance back to 1000)     |                  
```

**Problem**: Transaction B saw data that was never committed.

#### 2. Non-Repeatable Read
Same query returns different results within one transaction:

```
Time | Transaction A              | Transaction B
-----|----------------------------|------------------
1    | SELECT balance             |
     | FROM accounts              |
     | WHERE id = 1               |
     | -- Returns 1000            |
2    |                            | UPDATE accounts
     |                            | SET balance = 500
     |                            | WHERE id = 1
     |                            | COMMIT
3    | SELECT balance             |
     | FROM accounts              |
     | WHERE id = 1               |
     | -- Returns 500! Changed!   |
```

**Problem**: Same read within transaction A gives different results.

#### 3. Phantom Read
New rows appear between queries:

```
Time | Transaction A              | Transaction B
-----|----------------------------|------------------
1    | SELECT COUNT(*)            |
     | FROM orders                |
     | WHERE user_id = 1          |
     | -- Returns 5               |
2    |                            | INSERT INTO orders
     |                            | (user_id) VALUES (1)
     |                            | COMMIT
3    | SELECT COUNT(*)            |
     | FROM orders                |
     | WHERE user_id = 1          |
     | -- Returns 6! New row!     |
```

**Problem**: New rows "appeared" during the transaction.

### Setting Isolation Level in SQLAlchemy

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# Set on engine
engine = create_engine(
    'postgresql://user:pass@localhost/db',
    isolation_level='SERIALIZABLE'
)

# Or per-connection
with engine.connect() as conn:
    conn.execution_options(isolation_level='REPEATABLE READ')
    # ... do work
```

### Locking Strategies

#### 1. Optimistic Locking (Version Column)

Assume conflicts are rare:

```python
class Account(Base):
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True)
    balance = Column(Float)
    version = Column(Integer, default=0)  # Version tracking

def transfer_with_optimistic_locking(session, from_id, to_id, amount):
    account = session.query(Account).filter_by(id=from_id).first()
    old_version = account.version
    
    account.balance -= amount
    account.version += 1
    
    # Update only if version hasn't changed
    rows_updated = session.query(Account)\
        .filter_by(id=from_id, version=old_version)\
        .update({'balance': account.balance, 'version': account.version})
    
    if rows_updated == 0:
        raise ConcurrentModificationError("Account was modified by another transaction")
    
    session.commit()
```

#### 2. Pessimistic Locking (Lock Rows)

Lock rows to prevent concurrent access:

```python
from sqlalchemy import select

def transfer_with_pessimistic_locking(session, from_id, to_id, amount):
    # Lock both accounts
    accounts = session.execute(
        select(Account)
        .where(Account.id.in_([from_id, to_id]))
        .with_for_update()  # SELECT ... FOR UPDATE
    ).scalars().all()
    
    from_account = next(a for a in accounts if a.id == from_id)
    to_account = next(a for a in accounts if a.id == to_id)
    
    from_account.balance -= amount
    to_account.balance += amount
    
    session.commit()  # Locks released here
```

---

## 4. Durability: Committed Data is Safe

### The Guarantee

**Once a transaction commits, the changes persist** - even if the system crashes immediately after.

```
┌──────────────────────────────────────────────────────┐
│         Durability Guarantee                         │
├──────────────────────────────────────────────────────┤
│                                                      │
│  1. BEGIN Transaction                                │
│     │                                                │
│     ▼                                                │
│  2. Make Changes                                     │
│     │                                                │
│     ▼                                                │
│  3. COMMIT ◄──────────── Point of No Return         │
│     │                                                │
│     ▼                                                │
│  ┌────────────────────────┐                         │
│  │ ⚡ POWER FAILURE! ⚡   │                         │
│  └────────────────────────┘                         │
│     │                                                │
│     ▼                                                │
│  4. System Restarts                                  │
│     │                                                │
│     ▼                                                │
│  5. ✅ Data is STILL there! (Durable)               │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### How Databases Ensure Durability

#### 1. Write-Ahead Logging (WAL)

Before modifying data on disk, write the change to a log:

```
1. Transaction starts: BEGIN
2. Changes written to log (fast, sequential write)
3. Log synced to disk (fsync)
4. Transaction commits
5. Changes applied to database files (can happen later)
```

**Why?**: If system crashes after step 4, database can replay the log on restart.

#### 2. Checkpoints

Periodically flush all changes from log to main database files:

```
Time | Event
-----|--------------------------------------
T1   | Many transactions commit (logged)
T2   | CHECKPOINT: Flush all to main DB
T3   | Can now truncate old log entries
```

### Durability in SQLAlchemy

```python
# Commit ensures durability
with Session(engine) as session:
    user = User(name="Alice")
    session.add(user)
    session.commit()  # ✅ Data is now durable
    
    # Even if power fails here, Alice exists in database

# Flush does NOT guarantee durability
with Session(engine) as session:
    user = User(name="Bob")
    session.add(user)
    session.flush()  # ⚠️ Sent to DB but not committed
    
    # If power fails here, Bob might be lost
```

### Testing Durability

```python
import os
import signal

def test_durability():
    # Write data
    with Session(engine) as session:
        session.add(User(name="Test"))
        session.commit()
    
    # Simulate crash (in testing only!)
    # os.kill(os.getpid(), signal.SIGKILL)
    
    # Restart and verify
    with Session(engine) as session:
        user = session.query(User).filter_by(name="Test").first()
        assert user is not None, "Data should survive crash"
```

---

## 5. ACID in Practice: Common Patterns

### Pattern 1: Unit of Work

Group related changes into one transaction:

```python
def create_order(session, user_id, items):
    """Creates order with line items in one transaction"""
    order = Order(user_id=user_id, status='PENDING')
    session.add(order)
    session.flush()  # Get order.id
    
    for item_data in items:
        line_item = LineItem(
            order_id=order.id,
            product_id=item_data['product_id'],
            quantity=item_data['quantity'],
            price=item_data['price']
        )
        session.add(line_item)
    
    order.total = sum(item['price'] * item['quantity'] for item in items)
    
    session.commit()  # All or nothing
```

### Pattern 2: Retry on Conflict

Handle transient failures:

```python
from sqlalchemy.exc import OperationalError
import time

def retry_transaction(func, max_attempts=3):
    for attempt in range(max_attempts):
        try:
            return func()
        except OperationalError as e:
            if 'deadlock' in str(e).lower() and attempt < max_attempts - 1:
                time.sleep(0.1 * (2 ** attempt))  # Exponential backoff
                continue
            raise
```

### Pattern 3: Read-Modify-Write with Validation

```python
def update_with_validation(session, user_id, changes):
    # Read
    user = session.query(User).filter_by(id=user_id).with_for_update().first()
    
    # Validate
    if changes.get('email') and not is_valid_email(changes['email']):
        raise ValueError("Invalid email")
    
    # Modify
    for key, value in changes.items():
        setattr(user, key, value)
    
    # Write
    session.commit()
```

---

## 6. ACID vs BASE and CAP Context

### BASE in one minute
- **Basically Available**: The system favors availability under partition/failure.
- **Soft state**: State may change over time without new input (due to replication, repair).
- **Eventual consistency**: Replicas converge, but reads can be stale.

BASE trades some safety guarantees for lower latency/high availability. It’s not the opposite of ACID—many real systems mix ACID for core invariants and BASE for edges (caches, feeds, search).

### Where CAP comes in
In the presence of a network partition, a distributed system must choose between strict **Consistency** (often read as linearizability) and **Availability**. ACID addresses transaction semantics; CAP addresses a distributed trade-off. Snapshot isolation and serializability can be achieved in distributed systems (e.g., with consensus), but may reduce availability under partitions.

### Choosing the right model
- Use **ACID transactions** for money, inventory, identity, authorization, and data that must never be inconsistent.
- Use **BASE patterns** for non-critical, read-heavy paths where stale data is acceptable (caching layers, activity feeds, analytics aggregates).

See also: related sessions for anomalies (lost updates, write skew), snapshot isolation vs serializability, and idempotency patterns.

---

## 6. Trade-offs and Performance

### ACID vs Performance

Stronger ACID guarantees = Lower performance:

- **Serializable** isolation: Safest but slowest
- **Read Committed**: Good balance for most applications
- **Read Uncommitted**: Fastest but dangerous

### When to Relax ACID

Some applications prioritize performance over strict consistency:

1. **Analytics/Reporting**: Dirty reads acceptable
2. **Caching**: Eventually consistent is fine
3. **Logging**: Losing some logs tolerable
4. **Metrics**: Approximate counts okay

### NoSQL and "BASE"

Some NoSQL databases trade ACID for:
- **B**asically **A**vailable
- **S**oft state
- **E**ventual consistency

**Example**: Eventually consistent cache:
```python
def get_user(user_id):
    # Try cache first (might be stale)
    cached = cache.get(f'user:{user_id}')
    if cached:
        return cached
    
    # Fall back to database (authoritative)
    user = db.query(User).get(user_id)
    cache.set(f'user:{user_id}', user, ttl=300)
    return user
```

---

## 💡 Key Takeaways

1. **Atomicity**: Use transactions to group related operations
2. **Consistency**: Enforce rules at database AND application level
3. **Isolation**: Choose the right isolation level for your use case
4. **Durability**: Commit means "saved forever"
5. **Trade-offs**: Stronger guarantees = lower performance
6. **Testing**: Write tests that verify ACID properties

---

## 🎯 Common Mistakes

❌ **Mistake 1**: Auto-commit after every statement
```python
session.autocommit = True  # DON'T DO THIS
```

❌ **Mistake 2**: Long-running transactions holding locks
```python
with session.begin():
    rows = session.query(Account).all()
    for row in rows:
        time.sleep(1)  # Holding locks for too long!
        row.balance += 1
```

❌ **Mistake 3**: Catching exceptions without rollback
```python
try:
    session.add(user)
    session.commit()
except:
    pass  # Should call session.rollback()!
```

✅ **Correct Pattern**:
```python
try:
    session.add(user)
    session.commit()
except Exception as e:
    session.rollback()
    raise
```

---

## 🎯 Ready for Practice?

Now head to the exercises to see ACID in action:
1. [Exercise 1: Atomicity](exercises/ex1_atomicity.py)
2. [Exercise 2: Consistency](exercises/ex2_consistency.py)
3. [Exercise 3: Isolation](exercises/ex3_isolation.py)
4. [Exercise 4: Durability](exercises/ex4_durability.py)
5. [Challenge: Banking System](exercises/challenge_banking.py)

