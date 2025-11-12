# Session 5: Theory - SQLAlchemy ORM Basics

## Introduction

The SQLAlchemy ORM (Object-Relational Mapper) allows you to work with Python classes and objects instead of writing SQL. It's built on top of Core and provides a higher-level, more Pythonic interface for database operations.

---

## 1. Declarative Base

The Declarative system is the typical way to define ORM models.

### Basic Model Definition

```python
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    age = Column(Integer)
    
    def __repr__(self):
        return f"<User(username='{self.username}', email='{self.email}')>"
```

### Modern Type Annotations (SQLAlchemy 2.0+)

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from typing import Optional

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    age: Mapped[Optional[int]]  # Nullable
    
    def __repr__(self):
        return f"<User(username='{self.username}')>"
```

### Column Types

```python
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON
from datetime import datetime

class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    in_stock = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    metadata_json = Column(JSON)  # PostgreSQL/MySQL
```

---

## 2. Session Management

The Session is your gateway to the database. It manages a "unit of work" pattern.

```
Session Lifecycle:

┌────────────────────────────────────────────────────────────┐
│                     Session States                         │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  ┌──────────┐                                             │
│  │ TRANSIENT│  (Object created, not in session)           │
│  └────┬─────┘                                             │
│       │ session.add()                                      │
│       ▼                                                    │
│  ┌──────────┐                                             │
│  │ PENDING  │  (In session, not in database)              │
│  └────┬─────┘                                             │
│       │ session.flush() or commit()                       │
│       ▼                                                    │
│  ┌────────────┐                                           │
│  │ PERSISTENT │  (In session AND in database)             │
│  └────┬───┬───┘                                           │
│       │   │ session.delete()                              │
│       │   ▼                                                │
│       │  ┌─────────┐                                      │
│       │  │ DELETED │  (Marked for deletion)               │
│       │  └────┬────┘                                      │
│       │       │ session.commit()                          │
│       ▼       ▼                                            │
│  ┌──────────────┐                                         │
│  │  DETACHED    │  (Was in session, now closed)           │
│  └──────────────┘                                         │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

### Creating a Session

```python
from sqlalchemy.orm import Session, sessionmaker

# Method 1: Direct Session
session = Session(engine)

# Method 2: SessionMaker (reusable)
SessionLocal = sessionmaker(bind=engine)
session = SessionLocal()

# Method 3: Context Manager (recommended)
with Session(engine) as session:
    # Do work
    session.commit()
# Automatically closes
```

### Session Lifecycle

```python
# 1. Create session
session = Session(engine)

# 2. Add objects (transient → pending)
user = User(username='alice')
session.add(user)

# 3. Flush (pending → persistent, but not committed)
session.flush()  # Sends INSERT to DB, but in transaction

# 4. Commit (makes changes permanent)
session.commit()  # Or rollback() to undo

# 5. Close session
session.close()
```

### Object States

```python
# Transient: Not in session, not in database
user = User(username='alice')

# Pending: In session, not yet in database
session.add(user)

# Persistent: In session AND in database
session.commit()  # Now persistent

# Detached: Was in session, but session closed
session.close()  # user is now detached

# Deleted: Marked for deletion
session.delete(user)
session.commit()  # Now deleted from DB
```

---

## 3. CRUD Operations

### Create (INSERT)

```python
# Single object
user = User(username='alice', email='alice@example.com', age=30)
session.add(user)
session.commit()

# Multiple objects
users = [
    User(username='bob', email='bob@example.com'),
    User(username='carol', email='carol@example.com')
]
session.add_all(users)
session.commit()

# Access generated ID
print(f"Created user with ID: {user.id}")
```

### Read (SELECT)

```python
# Get by primary key
user = session.get(User, 1)

# Query all
users = session.query(User).all()

# Query with filter
users = session.query(User).filter_by(age=30).all()
users = session.query(User).filter(User.age > 25).all()

# Get first result
user = session.query(User).filter_by(username='alice').first()

# Get one (raises if 0 or >1 results)
user = session.query(User).filter_by(username='alice').one()

# Count
count = session.query(User).count()
```

### Update

```python
# Method 1: Load and modify
user = session.get(User, 1)
user.email = 'newemail@example.com'
session.commit()  # Automatically detected and updated

# Method 2: Bulk update
session.query(User).filter(User.age < 18).update({'status': 'minor'})
session.commit()
```

### Delete

```python
# Method 1: Load and delete
user = session.get(User, 1)
session.delete(user)
session.commit()

# Method 2: Bulk delete
session.query(User).filter(User.age < 18).delete()
session.commit()
```

---

## 4. Querying

### Basic Queries

```python
# All records
users = session.query(User).all()

# Filter
users = session.query(User).filter(User.age > 25).all()
users = session.query(User).filter_by(username='alice').all()

# Multiple filters (AND)
users = session.query(User)\
    .filter(User.age > 18)\
    .filter(User.country == 'USA')\
    .all()

# OR conditions
from sqlalchemy import or_
users = session.query(User).filter(
    or_(User.age < 18, User.age > 65)
).all()

# IN clause
users = session.query(User).filter(
    User.country.in_(['USA', 'Canada', 'Mexico'])
).all()

# LIKE
users = session.query(User).filter(
    User.username.like('admin%')
).all()

# IS NULL / IS NOT NULL
users = session.query(User).filter(User.email.is_(None)).all()
users = session.query(User).filter(User.email.isnot(None)).all()
```

### Ordering

```python
from sqlalchemy import desc

# Ascending
users = session.query(User).order_by(User.username).all()

# Descending
users = session.query(User).order_by(desc(User.created_at)).all()

# Multiple columns
users = session.query(User)\
    .order_by(User.country, desc(User.age))\
    .all()
```

### Pagination

```python
# LIMIT
users = session.query(User).limit(10).all()

# OFFSET + LIMIT
users = session.query(User).offset(20).limit(10).all()

# Helper method
page = 3
per_page = 10
users = session.query(User)\
    .offset((page - 1) * per_page)\
    .limit(per_page)\
    .all()
```

### Aggregation

```python
from sqlalchemy import func

# Count
count = session.query(func.count(User.id)).scalar()
count = session.query(User).count()  # Shortcut

# Sum, Avg, Min, Max
total_age = session.query(func.sum(User.age)).scalar()
avg_age = session.query(func.avg(User.age)).scalar()
min_age = session.query(func.min(User.age)).scalar()
max_age = session.query(func.max(User.age)).scalar()

# Group by
results = session.query(
    User.country,
    func.count(User.id).label('user_count')
).group_by(User.country).all()

for country, count in results:
    print(f"{country}: {count} users")

# Having
results = session.query(
    User.country,
    func.count(User.id).label('user_count')
).group_by(User.country)\
 .having(func.count(User.id) > 100)\
 .all()
```

### Selecting Specific Columns

```python
# Select specific columns (returns tuples)
results = session.query(User.username, User.email).all()
for username, email in results:
    print(username, email)

# With labels
results = session.query(
    User.username,
    User.email.label('email_address')
).all()
```

---

## 5. Relationships (Preview)

We'll cover this in depth in Session 6, but here's a taste:

### One-to-Many

```python
from sqlalchemy.orm import relationship

class Author(Base):
    __tablename__ = 'authors'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    # Relationship
    books = relationship('Book', back_populates='author')

class Book(Base):
    __tablename__ = 'books'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    author_id = Column(Integer, ForeignKey('authors.id'))
    
    # Relationship
    author = relationship('Author', back_populates='books')

# Usage
author = Author(name='J.K. Rowling')
book1 = Book(title="Harry Potter 1", author=author)
book2 = Book(title="Harry Potter 2", author=author)

session.add_all([author, book1, book2])
session.commit()

# Traverse relationship
author = session.query(Author).first()
for book in author.books:
    print(book.title)
```

---

## 6. Working with Transactions

### Basic Transaction

```python
try:
    user = User(username='alice')
    session.add(user)
    session.commit()  # Success!
except Exception as e:
    session.rollback()  # Undo changes
    raise
finally:
    session.close()
```

### Context Manager (Automatic Rollback)

```python
with Session(engine) as session:
    with session.begin():
        user = User(username='alice')
        session.add(user)
        # Automatically commits on success
        # Automatically rolls back on exception
```

### Savepoints

```python
with Session(engine) as session:
    session.add(User(username='alice'))
    
    savepoint = session.begin_nested()
    try:
        session.add(User(username='bob'))
        savepoint.commit()
    except:
        savepoint.rollback()  # Only bob rolled back
    
    session.commit()  # alice still saved
```

---

## 7. Session Patterns

### Pattern 1: Session per Request (Web Apps)

```python
# At start of request
session = SessionLocal()

try:
    # Do work
    user = session.query(User).first()
    # ...
    session.commit()
except:
    session.rollback()
    raise
finally:
    session.close()
```

### Pattern 2: Scoped Session

```python
from sqlalchemy.orm import scoped_session

# Thread-local session
SessionLocal = scoped_session(sessionmaker(bind=engine))

# Use anywhere in same thread
user = SessionLocal().query(User).first()

# Cleanup
SessionLocal.remove()
```

### Pattern 3: Dependency Injection (FastAPI)

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# In route
@app.get("/users")
def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()
```

---

## 8. Query Performance Tips

### Use select() for Modern Syntax

```python
from sqlalchemy import select

# Modern (SQLAlchemy 2.0+)
stmt = select(User).where(User.age > 18)
users = session.execute(stmt).scalars().all()

# Legacy (still works)
users = session.query(User).filter(User.age > 18).all()
```

### Avoid N+1 Queries

```python
# BAD: N+1 queries
authors = session.query(Author).all()
for author in authors:
    print(author.books)  # Separate query for each author!

# GOOD: Eager loading (covered in Session 6)
from sqlalchemy.orm import joinedload
authors = session.query(Author).options(joinedload(Author.books)).all()
for author in authors:
    print(author.books)  # No extra queries!
```

### Use exists() for Existence Checks

```python
# BAD: Loads entire object
user = session.query(User).filter_by(email='test@example.com').first()
if user:
    print("User exists")

# GOOD: Just checks existence
exists = session.query(
    session.query(User).filter_by(email='test@example.com').exists()
).scalar()
if exists:
    print("User exists")
```

---

## 9. Common Patterns

### Get or Create

```python
def get_or_create(session, model, **kwargs):
    instance = session.query(model).filter_by(**kwargs).first()
    if instance:
        return instance, False
    else:
        instance = model(**kwargs)
        session.add(instance)
        session.flush()
        return instance, True

# Usage
user, created = get_or_create(session, User, username='alice')
if created:
    print("Created new user")
else:
    print("User already existed")
```

### Bulk Operations

```python
# Bulk insert
session.bulk_insert_mappings(User, [
    {'username': 'user1', 'email': 'user1@example.com'},
    {'username': 'user2', 'email': 'user2@example.com'},
])

# Bulk update
session.bulk_update_mappings(User, [
    {'id': 1, 'email': 'newemail1@example.com'},
    {'id': 2, 'email': 'newemail2@example.com'},
])
```

---

## 10. Debugging

### Enable SQL Logging

```python
engine = create_engine('sqlite:///db.db', echo=True)
```

### Inspect Query SQL

```python
from sqlalchemy.dialects import postgresql

query = session.query(User).filter(User.age > 18)
print(query.statement.compile(dialect=postgresql.dialect()))
```

### Check Object State

```python
from sqlalchemy import inspect

user = User(username='alice')
state = inspect(user)

print(state.transient)  # Not in session
session.add(user)
print(state.pending)    # In session, not in DB
session.commit()
print(state.persistent)  # In session and DB
```

---

## 💡 Key Takeaways

1. **Declarative Base** defines models as Python classes
2. **Session** manages database transactions and object lifecycle
3. **CRUD** operations are intuitive with ORM
4. **Query API** provides powerful filtering and aggregation
5. **Relationships** let you traverse data naturally
6. **Transactions** ensure data integrity
7. **Performance** requires understanding eager/lazy loading

---

## 🎯 Next Steps

Practice with the exercises:
1. [Exercise 1: First Models](exercises/ex1_first_models.py)
2. [Exercise 2: Session Patterns](exercises/ex2_session_patterns.py)
3. [Exercise 3: CRUD Application](exercises/ex3_crud_app.py)
4. [Exercise 4: Advanced Querying](exercises/ex4_advanced_queries.py)
5. [Project: Task Manager](exercises/project_task_manager.py)

