# Session 4: Theory - SQLAlchemy Core

## Introduction

SQLAlchemy Core is the foundation of SQLAlchemy. It provides a SQL Expression Language that allows you to construct and execute SQL queries using Python expressions. While the ORM is built on top of Core, you can use Core directly for situations where you need more control or better performance.

---

## 1. Architecture Overview

```
┌────────────────────────────────────────────────────────────┐
│                     Application Layer                      │
│                                                            │
│   ┌──────────────┐              ┌──────────────┐          │
│   │  ORM Layer   │              │  Core Direct │          │
│   │  (Optional)  │              │   Usage      │          │
│   └──────┬───────┘              └──────┬───────┘          │
│          │                             │                  │
│          └──────────────┬──────────────┘                  │
└────────────────────────┼───────────────────────────────────┘
                         │
            ┌────────────▼────────────┐
            │   SQLAlchemy Core       │ ◄─── TODAY'S FOCUS
            ├─────────────────────────┤
            │ • Engine                │
            │ • Connection Pool       │
            │ • MetaData              │
            │ • Table                 │
            │ • SQL Expression        │
            └────────────┬────────────┘
                         │
            ┌────────────▼────────────┐
            │   DBAPI Layer           │
            │   (psycopg2, pymysql)   │
            └────────────┬────────────┘
                         │
            ┌────────────▼────────────┐
            │   Database Server       │
            │   (PostgreSQL, MySQL)   │
            └─────────────────────────┘

Flow: Your Code → Core → DBAPI → Database
```

**Core Components:**

```
┌──────────────────────────────────────────────────────────┐
│  Engine                                                  │
│  • Creates connections                                   │
│  • Manages connection pool                               │
│  • Dialect-specific logic                                │
└────────────┬─────────────────────────────────────────────┘
             │
             ├──► Connection
             │    • Execute SQL statements
             │    • Transaction management
             │
             ├──► MetaData
             │    • Container for Table objects
             │    • Schema reflection
             │
             ├──► Table
             │    • Represents database table
             │    • Contains Column definitions
             │
             └──► SQL Expression Language
                  • Build queries in Python
                  • Type-safe SQL construction
```

---

## 2. Engine: The Starting Point

The Engine is the entry point for all SQLAlchemy Core applications.

### Creating an Engine

```python
from sqlalchemy import create_engine

# SQLite (file-based)
engine = create_engine('sqlite:///mydb.db')

# PostgreSQL
engine = create_engine('postgresql://user:password@localhost:5432/mydb')

# MySQL
engine = create_engine('mysql+pymysql://user:password@localhost:3306/mydb')

# With options
engine = create_engine(
    'postgresql://localhost/mydb',
    echo=True,              # Log all SQL
    pool_size=5,            # Connection pool size
    max_overflow=10,        # Max connections beyond pool_size
    pool_pre_ping=True,     # Verify connections before use
    pool_recycle=3600       # Recycle connections after 1 hour
)
```

### Connection URL Format

```
dialect+driver://username:password@host:port/database?option=value
```

**Examples:**
```python
# SQLite (relative path)
'sqlite:///relative/path/to/db.db'

# SQLite (absolute path)
'sqlite:////absolute/path/to/db.db'

# SQLite (in-memory)
'sqlite:///:memory:'

# PostgreSQL with psycopg2
'postgresql://scott:tiger@localhost/mydatabase'

# MySQL with PyMySQL
'mysql+pymysql://scott:tiger@localhost/mydatabase'

# With query parameters
'postgresql://localhost/mydb?client_encoding=utf8'
```

### Engine Methods

```python
# Get connection from pool
conn = engine.connect()

# Execute SQL
result = engine.execute("SELECT 1")

# Dispose of all connections
engine.dispose()

# Get raw DBAPI connection
dbapi_conn = engine.raw_connection()
```

---

## 3. MetaData and Table Definitions

MetaData is a container for Table objects and their schema information.

### Basic Table Definition

```python
from sqlalchemy import MetaData, Table, Column, Integer, String, Float, DateTime
from datetime import datetime

metadata = MetaData()

users_table = Table(
    'users',                    # Table name
    metadata,                   # MetaData object
    Column('id', Integer, primary_key=True),
    Column('username', String(50), unique=True, nullable=False),
    Column('email', String(100), unique=True, nullable=False),
    Column('age', Integer),
    Column('created_at', DateTime, default=datetime.utcnow)
)
```

### Column Types

```python
from sqlalchemy import (
    Integer, String, Text, Float, Numeric,
    Boolean, DateTime, Date, Time,
    JSON, ARRAY, LargeBinary
)

table = Table(
    'examples',
    metadata,
    Column('int_col', Integer),
    Column('string_col', String(255)),       # VARCHAR(255)
    Column('text_col', Text),                # Unlimited text
    Column('float_col', Float),
    Column('decimal_col', Numeric(10, 2)),   # DECIMAL(10,2)
    Column('bool_col', Boolean),
    Column('datetime_col', DateTime),
    Column('date_col', Date),
    Column('json_col', JSON),                # PostgreSQL/MySQL JSON
    Column('binary_col', LargeBinary)        # BLOB/BYTEA
)
```

### Column Constraints

```python
from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint

products = Table(
    'products',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(100), nullable=False),
    Column('price', Float, nullable=False),
    Column('stock', Integer, default=0),
    Column('category_id', Integer, ForeignKey('categories.id')),
    
    # Check constraint
    CheckConstraint('price > 0', name='positive_price'),
    CheckConstraint('stock >= 0', name='non_negative_stock'),
    
    # Unique constraint on multiple columns
    UniqueConstraint('name', 'category_id', name='unique_product_per_category')
)
```

### Indexes

```python
from sqlalchemy import Index

users = Table(
    'users',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('username', String(50)),
    Column('email', String(100)),
    Column('city', String(50)),
    Column('country', String(50))
)

# Create index
Index('idx_username', users.c.username)
Index('idx_location', users.c.city, users.c.country)  # Composite index
Index('idx_email_unique', users.c.email, unique=True)
```

### Foreign Keys

```python
from sqlalchemy import ForeignKey

categories = Table(
    'categories',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(50))
)

products = Table(
    'products',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(100)),
    Column('category_id', Integer, ForeignKey('categories.id', ondelete='CASCADE'))
)

# Or with explicit ForeignKeyConstraint
from sqlalchemy import ForeignKeyConstraint

orders = Table(
    'orders',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('user_id', Integer),
    ForeignKeyConstraint(['user_id'], ['users.id'])
)
```

### Creating Tables

```python
# Create all tables
metadata.create_all(engine)

# Create specific tables
metadata.create_all(engine, tables=[users_table, products_table])

# Drop all tables
metadata.drop_all(engine)

# Reflect existing database
metadata.reflect(bind=engine)

# Access reflected table
users = metadata.tables['users']
```

---

## 4. SQL Expression Language

### SELECT Queries

```python
from sqlalchemy import select

# Basic select
stmt = select(users)
# SQL: SELECT users.id, users.username, users.email FROM users

# Select specific columns
stmt = select(users.c.id, users.c.username)
# SQL: SELECT users.id, users.username FROM users

# Execute query
with engine.connect() as conn:
    result = conn.execute(stmt)
    for row in result:
        print(row.id, row.username)
```

### WHERE Clauses

```
Query Building Flow:

select(table)  ──┐
                 ├──► .where(condition)  ──┐
                 │                         ├──► .order_by()  ──┐
                 │                         │                    ├──► .limit()
                 │                         │                    │
                 ▼                         ▼                    ▼
            Basic Query            Filtered Query         Final Query
```

```python
from sqlalchemy import select, and_, or_, not_

# Simple filter
stmt = select(users).where(users.c.age > 18)

# Multiple conditions (AND)
stmt = select(users).where(
    users.c.age > 18,
    users.c.country == 'USA'
)
# Or explicitly:
stmt = select(users).where(and_(
    users.c.age > 18,
    users.c.country == 'USA'
))

# OR conditions
stmt = select(users).where(or_(
    users.c.age < 18,
    users.c.age > 65
))

# NOT
stmt = select(users).where(not_(users.c.is_active == False))

# IN clause
stmt = select(users).where(users.c.country.in_(['USA', 'Canada', 'Mexico']))

# LIKE
stmt = select(users).where(users.c.username.like('admin%'))

# BETWEEN
stmt = select(users).where(users.c.age.between(18, 65))

# IS NULL
stmt = select(users).where(users.c.email.is_(None))
stmt = select(users).where(users.c.email.isnot(None))
```

### Ordering and Limiting

```python
from sqlalchemy import select, desc

# ORDER BY
stmt = select(users).order_by(users.c.username)
stmt = select(users).order_by(desc(users.c.created_at))
stmt = select(users).order_by(users.c.country, desc(users.c.age))

# LIMIT and OFFSET
stmt = select(users).limit(10)
stmt = select(users).offset(20).limit(10)  # Pagination

# Combined
stmt = select(users)\
    .where(users.c.age > 18)\
    .order_by(desc(users.c.created_at))\
    .limit(10)
```

### Joins

```python
from sqlalchemy import select, join

# INNER JOIN
stmt = select(products, categories).select_from(
    products.join(categories, products.c.category_id == categories.c.id)
)

# Or more explicitly:
stmt = select(products, categories).join(
    categories,
    products.c.category_id == categories.c.id
)

# LEFT OUTER JOIN
stmt = select(products, categories).select_from(
    products.outerjoin(categories)
)

# Multiple joins
stmt = select(orders, users, products).select_from(
    orders
    .join(users, orders.c.user_id == users.c.id)
    .join(products, orders.c.product_id == products.c.id)
)

# Select specific columns from joins
stmt = select(
    products.c.name,
    categories.c.name.label('category_name')
).select_from(
    products.join(categories)
)
```

### Aggregation

```python
from sqlalchemy import func, select

# COUNT
stmt = select(func.count()).select_from(users)
stmt = select(func.count(users.c.id))

# SUM, AVG, MIN, MAX
stmt = select(
    func.sum(orders.c.total),
    func.avg(orders.c.total),
    func.min(orders.c.total),
    func.max(orders.c.total)
).select_from(orders)

# GROUP BY
stmt = select(
    users.c.country,
    func.count(users.c.id).label('user_count')
).group_by(users.c.country)

# HAVING
stmt = select(
    users.c.country,
    func.count(users.c.id).label('user_count')
).group_by(users.c.country)\
 .having(func.count(users.c.id) > 100)
```

### Subqueries

```python
from sqlalchemy import select

# Scalar subquery
subq = select(func.avg(products.c.price)).scalar_subquery()
stmt = select(products).where(products.c.price > subq)

# Subquery in FROM clause
subq = select(
    orders.c.user_id,
    func.sum(orders.c.total).label('total_spent')
).group_by(orders.c.user_id).subquery()

stmt = select(users, subq.c.total_spent).select_from(
    users.join(subq, users.c.id == subq.c.user_id)
)

# EXISTS
subq = select(orders.c.id).where(orders.c.user_id == users.c.id)
stmt = select(users).where(subq.exists())
```

### Common Table Expressions (CTE)

```python
from sqlalchemy import select

# Simple CTE
high_value_orders = select(
    orders.c.user_id,
    func.sum(orders.c.total).label('total')
).where(orders.c.total > 1000)\
 .group_by(orders.c.user_id)\
 .cte('high_value_orders')

stmt = select(users).join(
    high_value_orders,
    users.c.id == high_value_orders.c.user_id
)

# Recursive CTE (PostgreSQL)
# Example: Organizational hierarchy
employees = Table(
    'employees',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String),
    Column('manager_id', Integer, ForeignKey('employees.id'))
)

# Find all reports under a manager (recursive)
included = select(employees.c.id, employees.c.name, employees.c.manager_id)\
    .where(employees.c.id == 1)\
    .cte(name='included', recursive=True)

included_alias = included.alias()
employees_alias = employees.alias()

included = included.union_all(
    select(
        employees_alias.c.id,
        employees_alias.c.name,
        employees_alias.c.manager_id
    ).where(employees_alias.c.manager_id == included_alias.c.id)
)
```

---

## 5. INSERT, UPDATE, DELETE

### INSERT

```python
from sqlalchemy import insert

# Insert single row
stmt = insert(users).values(
    username='alice',
    email='alice@example.com',
    age=30
)

with engine.connect() as conn:
    result = conn.execute(stmt)
    conn.commit()
    print(f"Inserted row with id: {result.inserted_primary_key}")

# Insert multiple rows
stmt = insert(users)
with engine.connect() as conn:
    conn.execute(stmt, [
        {'username': 'bob', 'email': 'bob@example.com', 'age': 25},
        {'username': 'carol', 'email': 'carol@example.com', 'age': 28}
    ])
    conn.commit()

# Insert with returning (PostgreSQL)
stmt = insert(users).values(username='dave', email='dave@example.com')\
    .returning(users.c.id, users.c.username)
```

### UPDATE

```python
from sqlalchemy import update

# Update with WHERE
stmt = update(users).where(users.c.username == 'alice')\
    .values(age=31)

with engine.connect() as conn:
    result = conn.execute(stmt)
    conn.commit()
    print(f"Updated {result.rowcount} rows")

# Update multiple columns
stmt = update(users).where(users.c.id == 1)\
    .values(username='alice_updated', age=32)

# Update with subquery
avg_age = select(func.avg(users.c.age)).scalar_subquery()
stmt = update(users).where(users.c.age < avg_age)\
    .values(category='young')
```

### DELETE

```python
from sqlalchemy import delete

# Delete with WHERE
stmt = delete(users).where(users.c.age < 18)

with engine.connect() as conn:
    result = conn.execute(stmt)
    conn.commit()
    print(f"Deleted {result.rowcount} rows")

# Delete all (careful!)
stmt = delete(users)
```

---

## 6. Transactions

```
Transaction Lifecycle:

┌──────────────────────────────────────────────────────────┐
│                                                          │
│  BEGIN ──► Operation 1 ──► Operation 2 ──► Operation 3  │
│                               │              │           │
│                               │              │           │
│                               ▼              ▼           │
│                         ┌─────────┐    ┌─────────┐      │
│                         │ Success │    │ Error?  │      │
│                         └────┬────┘    └────┬────┘      │
│                              │              │           │
│                              ▼              ▼           │
│                         ┌─────────┐    ┌──────────┐    │
│                         │ COMMIT  │    │ ROLLBACK │    │
│                         │ (Save)  │    │ (Undo)   │    │
│                         └─────────┘    └──────────┘    │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### Basic Transaction

```python
from sqlalchemy import text

# Auto-commit (each statement is a transaction)
with engine.connect() as conn:
    conn.execute(insert(users).values(username='alice'))
    conn.commit()

# Multiple statements in one transaction
with engine.connect() as conn:
    conn.execute(insert(users).values(username='alice'))
    conn.execute(insert(orders).values(user_id=1, total=100))
    conn.commit()  # Both committed together
```

### Explicit Transactions

```python
# Using begin()
with engine.begin() as conn:
    conn.execute(insert(users).values(username='alice'))
    conn.execute(insert(orders).values(user_id=1, total=100))
    # Automatically commits at end of block
    # Automatically rolls back on exception

# Manual transaction control
conn = engine.connect()
trans = conn.begin()
try:
    conn.execute(insert(users).values(username='alice'))
    conn.execute(insert(orders).values(user_id=1, total=100))
    trans.commit()
except:
    trans.rollback()
    raise
finally:
    conn.close()
```

### Savepoints

```python
with engine.begin() as conn:
    # Main transaction
    conn.execute(insert(users).values(username='alice'))
    
    # Savepoint
    savepoint = conn.begin_nested()
    try:
        conn.execute(insert(orders).values(user_id=1, total=100))
        savepoint.commit()
    except:
        savepoint.rollback()
        # User insert still valid
```

---

## 7. Working with Results

### Accessing Result Rows

```python
# Execute query
with engine.connect() as conn:
    result = conn.execute(select(users))
    
    # Iterate over rows
    for row in result:
        print(row.id, row.username, row.email)
    
    # Access by column name
    row = result.first()
    print(row['username'])
    print(row.username)  # Attribute access
    
    # Access by index
    print(row[0], row[1], row[2])
    
    # Convert to tuple
    print(tuple(row))
    
    # Convert to dict
    print(dict(row))
```

### Result Methods

```python
result = conn.execute(select(users))

# Get all rows
rows = result.all()  # Returns list of Row objects

# Get one row
row = result.first()  # First row or None
row = result.one()    # Exactly one row or raise
row = result.one_or_none()  # One row, None, or raise if multiple

# Get scalar value (single column, single row)
count = conn.execute(select(func.count()).select_from(users)).scalar()

# Get single column as list
usernames = [row.username for row in result]

# Or using scalars()
result = conn.execute(select(users.c.username))
usernames = result.scalars().all()
```

---

## 8. Text SQL

Sometimes you need raw SQL:

```python
from sqlalchemy import text

# Execute raw SQL
with engine.connect() as conn:
    result = conn.execute(text("SELECT * FROM users WHERE age > 18"))
    
    # With parameters (safe from SQL injection)
    result = conn.execute(
        text("SELECT * FROM users WHERE age > :age"),
        {"age": 18}
    )
    
    # Multiple parameters
    result = conn.execute(
        text("SELECT * FROM users WHERE age > :min_age AND country = :country"),
        {"min_age": 18, "country": "USA"}
    )
```

---

## 9. Core vs ORM: When to Use Each

### Use Core When:

✅ **Performance is critical**
```python
# Bulk insert with Core (fast)
conn.execute(insert(users), data_list)
```

✅ **Complex SQL needed**
```python
# Window functions, CTEs, complex joins
stmt = select(...).with_cte(...)
```

✅ **Reporting/Analytics**
```python
# Aggregations, complex grouping
stmt = select(func.sum(...)).group_by(...)
```

✅ **Database-specific features**
```python
# PostgreSQL-specific syntax
from sqlalchemy.dialects.postgresql import insert
stmt = insert(users).on_conflict_do_nothing()
```

### Use ORM When:

✅ **CRUD operations**
✅ **Working with objects**
✅ **Relationship traversal**
✅ **Rapid development**

### Hybrid Approach (Best!)

```python
# Use ORM for objects
user = session.query(User).get(1)

# Use Core for complex queries
from sqlalchemy import select
stmt = select(User).where(...)
users = session.execute(stmt).scalars().all()
```

---

## 💡 Key Takeaways

1. **Engine** manages connections and pools
2. **MetaData** holds table definitions
3. **Table** represents database tables
4. **SQL Expression Language** lets you build queries in Python
5. **Core** gives you control, **ORM** gives you convenience
6. Use **transactions** for atomicity
7. **text()** for raw SQL when needed

---

## 🎯 Next Steps

Practice with the exercises:
1. [Exercise 1: Table Definition](exercises/ex1_table_definition.py)
2. [Exercise 2: CRUD Operations](exercises/ex2_crud_operations.py)
3. [Exercise 3: Complex Queries](exercises/ex3_complex_queries.py)
4. [Exercise 4: Transactions](exercises/ex4_transactions.py)

