# Session 1: Theory - Introduction to ACID and ORMs

## 1. Why Databases Matter

### What is a Database?

A database is an organized collection of structured data that can be:
- **Persisted**: Survives program restarts
- **Queried**: Retrieved efficiently
- **Updated**: Modified safely
- **Shared**: Accessed by multiple users/programs

### Why Not Just Use Files?

Consider storing user data in a JSON file:

```python
# users.json
[
    {"id": 1, "name": "Alice", "balance": 1000},
    {"id": 2, "name": "Bob", "balance": 500}
]
```

**Problems**:
1. **Concurrent Access**: What if two processes read/write simultaneously?
2. **Data Integrity**: How do you ensure valid data (e.g., balance ≥ 0)?
3. **Performance**: Searching requires reading the entire file
4. **Relationships**: How do you link orders to users efficiently?
5. **Transactions**: How do you ensure "transfer money" is atomic?

**Databases solve these problems!**

---

## 2. ACID Properties Overview

ACID is a set of properties that guarantee database transactions are processed reliably.

```
┌─────────────────────────────────────────┐
│              ACID                       │
│  Guarantees for Database Transactions   │
├─────────────────────────────────────────┤
│                                         │
│  A - Atomicity    "All or Nothing"      │
│  C - Consistency  "Rules Never Broken"  │
│  I - Isolation    "No Interference"     │
│  D - Durability   "Permanent Storage"   │
│                                         │
└─────────────────────────────────────────┘
```

### A - Atomicity
**"All or Nothing"**

A transaction is indivisible - either all operations succeed or none do.

**Example**: Bank Transfer
```
Transfer $100 from Alice to Bob:
1. Subtract $100 from Alice's account
2. Add $100 to Bob's account
```

**Flow Diagram**:
```
┌─────────────┐
│ START       │
│ Transaction │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ Deduct $100 from    │
│ Alice's account     │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐     ❌ CRASH?
│ Add $100 to         │────────────┐
│ Bob's account       │            │
└──────┬──────────────┘            │
       │                           │
       ▼                           ▼
┌─────────────┐         ┌──────────────────┐
│ ✅ COMMIT   │         │ ⏮️  ROLLBACK     │
│ Both succeed│         │ Both operations  │
└─────────────┘         │ are undone!      │
                        └──────────────────┘
```

If the system crashes after step 1, the money disappears! Atomicity ensures this never happens - both steps succeed together or both fail.

### C - Consistency
**"Rules Are Never Broken"**

The database moves from one valid state to another. All constraints and rules are maintained.

**Example**: Account Balance
- Rule: Balance must be ≥ 0
- If Alice has $50, you cannot transfer $100
- The database prevents this transaction

### I - Isolation
**"Transactions Don't Interfere"**

Concurrent transactions execute as if they're running alone.

**Example**: Two people booking the last concert ticket
- Person A checks: 1 ticket available
- Person B checks: 1 ticket available
- Both try to buy simultaneously
- Isolation ensures only one succeeds

### D - Durability
**"Committed Data is Safe"**

Once a transaction is committed, it's permanently stored (even if power fails).

**Example**: 
- You deposit $1000
- System says "Success!"
- Power outage occurs
- When the system restarts, your $1000 is still there

---

## 3. What is an ORM?

**ORM = Object-Relational Mapping**

An ORM translates between two worlds:
1. **Object-Oriented Programming** (Python classes and objects)
2. **Relational Databases** (tables, rows, and SQL)

```
┌──────────────────────────────────────────────────────┐
│                    Application                       │
│                                                      │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐     │
│  │  User    │    │  Order   │    │  Product │     │
│  │  Object  │    │  Object  │    │  Object  │     │
│  └────┬─────┘    └────┬─────┘    └────┬─────┘     │
│       │               │               │            │
└───────┼───────────────┼───────────────┼────────────┘
        │               │               │
        │    ┌──────────▼────────┐      │
        │    │                   │      │
        └───▶│   ORM Layer       │◀─────┘
             │  (SQLAlchemy)     │
             │                   │
             └────────┬──────────┘
                      │
        ┌─────────────▼──────────────┐
        │                            │
        │   SQL Queries & Results    │
        │                            │
        └─────────────┬──────────────┘
                      │
┌─────────────────────▼───────────────────────────────┐
│              Relational Database                    │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐         │
│  │  users   │  │  orders  │  │ products │         │
│  │  table   │  │  table   │  │  table   │         │
│  └──────────┘  └──────────┘  └──────────┘         │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### Without ORM (Raw SQL)

```python
import sqlite3

# Create connection
conn = sqlite3.connect('mydb.db')
cursor = conn.cursor()

# Create table
cursor.execute('''
    CREATE TABLE users (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT UNIQUE
    )
''')

# Insert data
cursor.execute(
    "INSERT INTO users (name, email) VALUES (?, ?)",
    ("Alice", "alice@example.com")
)
conn.commit()

# Query data
cursor.execute("SELECT * FROM users WHERE name = ?", ("Alice",))
row = cursor.fetchone()
print(f"ID: {row[0]}, Name: {row[1]}, Email: {row[2]}")  # Indices!
```

**Problems**:
- SQL strings scattered throughout code
- Manual parameter binding (SQL injection risk)
- Working with tuples/indices instead of objects
- No type checking
- Repetitive boilerplate

### With ORM (SQLAlchemy)

```python
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()

# Define model
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True)

# Create engine and tables
engine = create_engine('sqlite:///mydb.db')
Base.metadata.create_all(engine)

# Use the model
with Session(engine) as session:
    # Create
    alice = User(name="Alice", email="alice@example.com")
    session.add(alice)
    session.commit()
    
    # Query
    user = session.query(User).filter_by(name="Alice").first()
    print(f"ID: {user.id}, Name: {user.name}, Email: {user.email}")  # Attributes!
```

**Benefits**:
- Work with Python objects instead of SQL
- Type safety with IDE autocomplete
- Database-agnostic code (easier to switch databases)
- Built-in protection against SQL injection
- Automatic relationship handling

---

## 4. The Object-Relational Impedance Mismatch

ORMs bridge the gap between two different paradigms:

| Object-Oriented World | Relational World |
|----------------------|------------------|
| Classes | Tables |
| Objects | Rows |
| Attributes | Columns |
| References | Foreign Keys |
| Inheritance | ??? (No direct equivalent) |
| Collections | JOIN operations |
| Identity (is) | Primary Keys |
| Encapsulation | No concept |

**Example Mismatch - Inheritance**:

```python
# In OOP, we have inheritance
class Animal:
    name: str

class Dog(Animal):
    breed: str

class Cat(Animal):
    lives: int
```

In relational databases, there's no direct inheritance. ORMs solve this with strategies:
1. **Single Table Inheritance**: One table for all types with nullable columns
2. **Joined Table Inheritance**: Separate tables joined by foreign keys
3. **Concrete Table Inheritance**: Separate tables with duplicated columns

---

## 5. SQLAlchemy Ecosystem

SQLAlchemy is actually two libraries in one:

### SQLAlchemy Core
- Low-level, SQL-centric
- SQL Expression Language
- Direct SQL execution
- More control, more verbose

**Use when**: You need fine-grained SQL control

### SQLAlchemy ORM
- High-level, object-centric
- Work with Python classes
- Automatic query generation
- Less verbose, less control

**Use when**: You want productivity and maintainability

### Architecture

```
                    ┌─────────────────────────────────┐
                    │   Your Application Code         │
                    │   (Business Logic)              │
                    └────────────┬────────────────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        ▼                        ▼                        │
┌───────────────┐        ┌──────────────┐                │
│  ORM Layer    │        │ Core Direct  │                │
│  (High-Level) │        │ (SQL Exprs)  │                │
└───────┬───────┘        └──────┬───────┘                │
        │                       │                         │
        └───────────┬───────────┘                         │
                    │                                     │
                    ▼                                     │
        ┌────────────────────────┐                       │
        │   SQLAlchemy Core      │                       │
        │   • Engine             │                       │
        │   • Connection Pool    │                       │
        │   • SQL Expression     │                       │
        └────────────┬───────────┘                       │
                     │                                    │
                     ▼                                    │
        ┌────────────────────────┐                       │
        │   Database Driver      │                       │
        │   (psycopg2, pymysql)  │                       │
        └────────────┬───────────┘                       │
                     │                                    │
                     ▼                                    │
        ┌────────────────────────┐                       │
        │   Database Server      │                       │
        │   (PostgreSQL, MySQL)  │                       │
        └────────────────────────┘                       │
                                                          │
┌─────────────────────────────────────────────────────────┘
│
│  Two Paths:
│  Path 1: App → ORM → Core → Driver → Database
│  Path 2: App → Core → Driver → Database (bypass ORM)
│
└─────────────────────────────────────────────────────────┘
```

---

## 6. When to Use ORM vs Raw SQL

### Use ORM When:
- ✅ Building CRUD applications
- ✅ Working with well-defined models
- ✅ Need database portability
- ✅ Rapid development is priority
- ✅ Team has varying SQL skill levels

### Use Raw SQL When:
- ✅ Complex analytical queries
- ✅ Performance-critical operations
- ✅ Bulk operations (millions of rows)
- ✅ Database-specific features needed
- ✅ The query is simpler in SQL than ORM

### Hybrid Approach (Best!)
SQLAlchemy lets you mix both:

```python
# Use ORM for standard operations
user = session.query(User).filter_by(id=1).first()

# Use raw SQL for complex analytics
result = session.execute(text("""
    SELECT DATE_TRUNC('month', created_at) as month,
           COUNT(*) as user_count
    FROM users
    GROUP BY month
"""))
```

---

## 6.1 ACID vs BASE vs Transactions (Quick Primer)

This course uses ACID and transactions heavily. Here’s the concise mental model and how BASE differs.

| Concept | What it means | Why it matters |
|---|---|---|
| **Transaction** | A group of reads/writes treated as one logical unit | Simplifies error handling: all-or-nothing |
| **ACID** | Atomicity, Consistency, Isolation, Durability | Safety guarantees under faults and concurrency |
| **BASE** | Basically Available, Soft state, Eventual consistency | Prioritizes availability/latency over strict consistency |

Key distinctions:
- **ACID/Transactions**: Preferable for correctness-critical operations (money movement, inventory, identity, authorization).
- **BASE**: Useful for caches, feeds, analytics—places where stale data is tolerable and availability is paramount.

Pointers for deeper dive:
- Session 2: ACID deep dive (atomicity, consistency constraints, isolation levels, durability internals)
- Session 7: Practical transactions (locking, retries, savepoints, deadlock avoidance)

---

## 7. Key Terminology

| Term | Definition |
|------|------------|
| **Engine** | Manages database connections |
| **Session** | Unit of work with the database |
| **Model** | Python class representing a table |
| **Query** | Request for data from database |
| **Transaction** | Group of operations treated as one unit |
| **Commit** | Save changes permanently |
| **Rollback** | Undo changes |
| **Migration** | Script to change database schema |

---

## 8. Quick Reference: SQLAlchemy Patterns

### Creating an Engine
```python
from sqlalchemy import create_engine

# SQLite (file-based)
engine = create_engine('sqlite:///mydb.db')

# PostgreSQL
engine = create_engine('postgresql://user:password@localhost/dbname')

# MySQL
engine = create_engine('mysql+pymysql://user:password@localhost/dbname')
```

### Defining a Model
```python
from sqlalchemy.orm import declarative_base, Mapped, mapped_column

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column()
    email: Mapped[str] = mapped_column(unique=True)
```

### Using a Session
```python
from sqlalchemy.orm import Session

with Session(engine) as session:
    # Do work
    user = User(name="Alice")
    session.add(user)
    session.commit()  # Save changes
```

---

## 💡 Key Takeaways

1. **ACID properties** ensure reliable database transactions
2. **ORMs** map objects to database tables, improving productivity
3. **SQLAlchemy** offers both low-level (Core) and high-level (ORM) interfaces
4. Use the **right tool** for the job - sometimes raw SQL is better
5. Understanding the **impedance mismatch** helps you use ORMs effectively

---

## 🎯 Ready for Practice?

Now that you understand the theory, head to the exercises:
1. [Exercise 1: Environment Setup](exercises/ex1_setup.py)
2. [Exercise 2: Database Exploration](exercises/ex2_explore_databases.py)
3. [Exercise 3: First Connection](exercises/ex3_first_connection.py)

