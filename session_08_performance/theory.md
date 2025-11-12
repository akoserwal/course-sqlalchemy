# Session 8: Theory - Performance and Best Practices

## Introduction

Writing correct code is just the first step. This session covers how to make your SQLAlchemy applications fast and maintainable.

---

## 1. The N+1 Query Problem

```
The N+1 Problem Visualized:

┌─────────────────────────────────────────────────────────┐
│  Query 1: SELECT * FROM authors                         │
│  Returns: [Alice, Bob, Carol]                           │
└───────────────────────┬─────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│ Query 2:      │ │ Query 3:      │ │ Query 4:      │
│ SELECT *      │ │ SELECT *      │ │ SELECT *      │
│ FROM books    │ │ FROM books    │ │ FROM books    │
│ WHERE         │ │ WHERE         │ │ WHERE         │
│ author_id=1   │ │ author_id=2   │ │ author_id=3   │
└───────────────┘ └───────────────┘ └───────────────┘

Total: 1 + 3 = 4 queries
If 1000 authors → 1001 queries! 💀

SOLUTION: Eager Loading
────────────────────────
Query 1: SELECT authors.*, books.*
         FROM authors
         LEFT JOIN books ON authors.id = books.author_id

Total: 1 query ✅
```

### The Problem Explained

```python
# Query 1: Get all authors (1 query)
authors = session.query(Author).all()

# Queries 2-N+1: Get books for each author (N queries)
for author in authors:
    print(f"{author.name}:")
    for book in author.books:  # Lazy load - separate query!
        print(f"  - {book.title}")

# Total: 1 + N queries (terrible for N = 1000!)
```

### Solution 1: Eager Loading with joinedload

```python
from sqlalchemy.orm import joinedload

# Single query with LEFT OUTER JOIN
authors = session.query(Author)\
    .options(joinedload(Author.books))\
    .all()

# Now only 1 query total!
for author in authors:
    for book in author.books:
        print(book.title)
```

### Solution 2: selectinload for Large Collections

```python
from sqlalchemy.orm import selectinload

# 2 queries: authors, then SELECT books WHERE author_id IN (...)
authors = session.query(Author)\
    .options(selectinload(Author.books))\
    .all()

# Better for one-to-many with many related objects
```

### Nested Eager Loading

```python
# Load authors -> books -> reviews (3 levels)
authors = session.query(Author)\
    .options(
        selectinload(Author.books)
        .selectinload(Book.reviews)
    )\
    .all()
```

---

## 2. Query Optimization Techniques

### Use Indexes

```python
# Without index: Full table scan
users = session.query(User).filter_by(email='test@example.com').first()

# With index: Fast lookup
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100), index=True)  # Add index!
```

### Select Only Needed Columns

```python
# BAD: Loads all columns
users = session.query(User).all()

# GOOD: Loads only needed columns
users = session.query(User.id, User.username).all()
```

### Use exists() for Existence Checks

```python
# BAD: Loads entire object
user = session.query(User).filter_by(email='test@example.com').first()
if user:
    print("exists")

# GOOD: Just checks existence
from sqlalchemy import exists
exists_query = session.query(exists().where(User.email == 'test@example.com'))
if session.query(exists_query).scalar():
    print("exists")
```

### Batch Operations

```python
# BAD: N commits
for user_data in large_list:
    user = User(**user_data)
    session.add(user)
    session.commit()  # Very slow!

# GOOD: Single commit
for user_data in large_list:
    user = User(**user_data)
    session.add(user)
session.commit()  # Much faster!

# BEST: Bulk insert (bypasses ORM overhead)
session.bulk_insert_mappings(User, large_list)
session.commit()
```

---

## 3. Connection Pooling

```
Connection Pool Diagram:

┌────────────────────────────────────────────────────────┐
│                  Application                           │
│                                                        │
│  Thread 1   Thread 2   Thread 3   Thread 4            │
│     │          │          │          │                │
│     ▼          ▼          ▼          ▼                │
└─────┼──────────┼──────────┼──────────┼────────────────┘
      │          │          │          │
      │          │          │          │
┌─────▼──────────▼──────────▼──────────▼────────────────┐
│           Connection Pool (Engine)                     │
│                                                        │
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐   │
│  │Conn 1│  │Conn 2│  │Conn 3│  │Conn 4│  │Conn 5│   │
│  │ ✅   │  │ ✅   │  │ ✅   │  │ 🔒   │  │ 🔒   │   │
│  │Avail │  │Avail │  │Avail │  │ In   │  │ In   │   │
│  │      │  │      │  │      │  │ Use  │  │ Use  │   │
│  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘   │
│                                                        │
│  Pool Size: 5                                          │
│  Max Overflow: 10 (can create 10 more if needed)      │
└────────────────────────────┬───────────────────────────┘
                             │
                ┌────────────┼────────────┐
                ▼            ▼            ▼
            ┌────────┐  ┌────────┐  ┌────────┐
            │  DB    │  │  DB    │  │  DB    │
            │ Conn 1 │  │ Conn 2 │  │ Conn 3 │
            └────────┘  └────────┘  └────────┘

Benefits:
• Reuse connections (faster than creating new ones)
• Limit concurrent connections (protect database)
• Automatic connection management
```

### Understanding the Pool

```python
engine = create_engine(
    'postgresql://localhost/mydb',
    pool_size=5,              # Keep 5 connections in pool
    max_overflow=10,          # Allow 10 more if needed
    pool_timeout=30,          # Wait 30s for available connection
    pool_recycle=3600,        # Recycle connections after 1 hour
    pool_pre_ping=True        # Verify connection before use
)
```

### Pool Types

```python
from sqlalchemy.pool import QueuePool, NullPool, StaticPool

# QueuePool (default for most databases)
engine = create_engine('postgresql://...', poolclass=QueuePool)

# NullPool (no pooling - for serverless)
engine = create_engine('postgresql://...', poolclass=NullPool)

# StaticPool (single connection - for SQLite)
engine = create_engine('sqlite:///db.db', poolclass=StaticPool)
```

### Monitoring Pool Status

```python
from sqlalchemy import event

@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    print(f"Connection created: {id(dbapi_conn)}")

@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_conn, connection_record, connection_proxy):
    print(f"Connection checked out: {id(dbapi_conn)}")

@event.listens_for(engine, "checkin")
def receive_checkin(dbapi_conn, connection_record):
    print(f"Connection returned: {id(dbapi_conn)}")
```

---

## 4. Database Migrations with Alembic

```
Migration Workflow:

┌─────────────────────────────────────────────────────────┐
│                  Development Cycle                      │
│                                                         │
│  1. Modify Models    2. Generate        3. Review       │
│     (models.py)         Migration          Migration    │
│                         Script             File         │
│         │                  │                  │         │
│         ▼                  ▼                  ▼         │
│   ┌──────────┐      ┌──────────┐      ┌──────────┐    │
│   │ Add new  │─────▶│ alembic  │─────▶│ Check    │    │
│   │ column   │      │ revision │      │ SQL      │    │
│   └──────────┘      │--autogen │      └──────────┘    │
│                     └──────────┘            │          │
│                                             ▼          │
│  4. Apply to DB     5. Test         6. Commit         │
│                                                         │
│   ┌──────────┐      ┌──────────┐      ┌──────────┐    │
│   │ alembic  │─────▶│ Verify   │─────▶│ Git      │    │
│   │ upgrade  │      │ changes  │      │ commit   │    │
│   │ head     │      └──────────┘      └──────────┘    │
│   └──────────┘                                         │
│                                                         │
└─────────────────────────────────────────────────────────┘

Migration History:

initial ───► add_users ───► add_orders ───► add_index
(abc123)     (def456)        (ghi789)        (jkl012)
                                               ▲
                                               │
                                            HEAD (current)
```

### Setup Alembic

```bash
# Install
pip install alembic

# Initialize
alembic init alembic

# Configure alembic.ini
sqlalchemy.url = postgresql://user:pass@localhost/mydb
```

### Create Migration

```bash
# Auto-generate migration from models
alembic revision --autogenerate -m "Add users table"

# Or create empty migration
alembic revision -m "Custom migration"
```

### Migration File

```python
"""Add users table

Revision ID: abc123
Create Date: 2024-01-01 12:00:00
"""

from alembic import op
import sqlalchemy as sa

# Revision identifiers
revision = 'abc123'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('username', sa.String(50), nullable=False),
        sa.Column('email', sa.String(100), nullable=False)
    )
    op.create_index('ix_users_email', 'users', ['email'])

def downgrade():
    op.drop_index('ix_users_email')
    op.drop_table('users')
```

### Run Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Upgrade one version
alembic upgrade +1

# Downgrade one version
alembic downgrade -1

# Show current version
alembic current

# Show history
alembic history
```

---

## 5. Best Practices

### 1. Session Management

```python
# ✅ GOOD: Context manager
with Session(engine) as session:
    user = session.query(User).first()
    # Session automatically closed

# ❌ BAD: Manual management
session = Session(engine)
user = session.query(User).first()
# Forgot to close! Memory leak!
```

### 2. Commit Strategically

```python
# ✅ GOOD: Commit once after all changes
with Session(engine) as session:
    for data in large_list:
        session.add(User(**data))
    session.commit()  # Single commit

# ❌ BAD: Commit in loop
with Session(engine) as session:
    for data in large_list:
        session.add(User(**data))
        session.commit()  # Very slow!
```

### 3. Use Appropriate Loading

```python
# ✅ GOOD: Eager load when you know you'll use it
users = session.query(User).options(joinedload(User.profile)).all()
for user in users:
    print(user.profile.bio)

# ❌ BAD: Lazy load in loop (N+1)
users = session.query(User).all()
for user in users:
    print(user.profile.bio)  # Separate query each time!
```

### 4. Handle Exceptions

```python
# ✅ GOOD: Proper exception handling
try:
    with Session(engine) as session:
        session.add(user)
        session.commit()
except IntegrityError:
    # Handle constraint violation
    raise UserAlreadyExists()

# ❌ BAD: Bare except
try:
    session.add(user)
    session.commit()
except:
    pass  # Swallowing all errors!
```

### 5. Close Sessions

```python
# ✅ GOOD: Use context manager
with Session(engine) as session:
    do_work(session)
# Automatically closed

# ❌ BAD: Long-lived session
session = Session(engine)
# ... lots of code ...
# Session holds objects in memory, locks, etc.
```

### 6. Use Bulk Operations

```python
# ✅ GOOD: Bulk operations for large datasets
session.bulk_insert_mappings(User, user_dicts)

# ❌ BAD: Individual inserts
for user_dict in user_dicts:
    session.add(User(**user_dict))
```

---

## 6. Performance Monitoring

### Enable SQL Logging

```python
import logging

# Show all SQL
logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

# Or via engine
engine = create_engine('postgresql://...', echo=True)
```

### Query Performance Analysis

```python
from sqlalchemy import event
import time

@event.listens_for(engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    conn.info.setdefault('query_start_time', []).append(time.time())

@event.listens_for(engine, "after_cursor_execute")
def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    total = time.time() - conn.info['query_start_time'].pop()
    print(f"Query took {total:.4f}s: {statement[:100]}")
```

### Using EXPLAIN

```python
from sqlalchemy import text

# Get query plan
query = session.query(User).filter(User.age > 18)
result = session.execute(text(f"EXPLAIN {str(query)}")
for row in result:
    print(row)
```

---

## 7. Common Anti-Patterns

### Anti-Pattern 1: Loading All to Count

```python
# ❌ BAD
users = session.query(User).all()
count = len(users)  # Loaded everything just to count!

# ✅ GOOD
count = session.query(User).count()
```

### Anti-Pattern 2: Updating in Loop

```python
# ❌ BAD
for user in session.query(User).all():
    user.status = 'active'
    session.commit()  # Commit each!

# ✅ GOOD
session.query(User).update({'status': 'active'})
session.commit()  # Single commit
```

### Anti-Pattern 3: Not Reusing Engine

```python
# ❌ BAD: Creating engine in function
def get_users():
    engine = create_engine('postgresql://...')  # Don't do this!
    session = Session(engine)
    return session.query(User).all()

# ✅ GOOD: Reuse engine
engine = create_engine('postgresql://...')  # Create once

def get_users():
    with Session(engine) as session:
        return session.query(User).all()
```

---

## 💡 Key Takeaways

1. **Avoid N+1 queries** with eager loading
2. **Use indexes** on frequently queried columns
3. **Bulk operations** for large datasets
4. **Connection pooling** for performance
5. **Alembic** for schema migrations
6. **Close sessions** properly
7. **Monitor and profile** your queries

---

## 🎯 Next Steps

Practice with the exercises:
1. [Exercise 1: Finding N+1 Problems](exercises/ex1_n_plus_one.py)
2. [Exercise 2: Query Optimization](exercises/ex2_optimization.py)
3. [Exercise 3: Connection Pooling](exercises/ex3_connection_pooling.py)
4. [Exercise 4: Alembic Migrations](exercises/ex4_migrations.py)
5. [Project: Performance Audit](exercises/project_audit.py)

