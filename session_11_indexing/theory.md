# Mastering Database Indexes - Complete Guide

## Table of Contents

1. [What is an Index?](#what-is-an-index)
2. [How Indexes Work](#how-indexes-work)
3. [Index Types](#index-types)
4. [Composite Indexes](#composite-indexes)
5. [Covering Indexes](#covering-indexes)
6. [Partial Indexes](#partial-indexes)
7. [Expression Indexes](#expression-indexes)
8. [Index Performance](#index-performance)
9. [Index Maintenance](#index-maintenance)
10. [Best Practices](#best-practices)

---

## What is an Index?

### The Book Analogy

An index in a database is like an index in a book:

```
Without Index (Book):
Looking for "SQLAlchemy"
→ Read every page from beginning to end
→ 500 pages = slow!

With Index (Book):
Look up "SQLAlchemy" in index
→ Index says: "Page 237"
→ Jump directly to page 237
→ Found in seconds!
```

### Database Context

```sql
-- Without index: TABLE SCAN
SELECT * FROM users WHERE email = 'john@example.com';
-- Scans EVERY row (1 million rows = slow!)

-- With index on email: INDEX SEEK
SELECT * FROM users WHERE email = 'john@example.com';
-- Uses index to find row instantly (milliseconds)
```

### The Trade-off

```
┌────────────────────────────────────────┐
│         INDEX TRADE-OFF                │
├────────────────────────────────────────┤
│                                        │
│  Benefits:                             │
│    ✅ Much faster reads (10-1000x)    │
│    ✅ Faster WHERE, JOIN, ORDER BY    │
│    ✅ Enforces uniqueness             │
│                                        │
│  Costs:                                │
│    ❌ Slower writes (INSERT/UPDATE)   │
│    ❌ More disk space                 │
│    ❌ Maintenance overhead            │
│                                        │
└────────────────────────────────────────┘
```

---

## How Indexes Work

### B-Tree Structure (Most Common Index Type)

**B-Tree = Balanced Tree**

```
                    [50]
                   /    \
              [25]        [75]
             /    \      /    \
         [10]  [35]  [60]  [90]
        /  \   /  \  /  \  /  \
     Data Data ... ... ... Data
```

**Properties:**
- Sorted data structure
- Logarithmic search time: O(log n)
- Self-balancing
- Efficient for range queries

### How a Lookup Works

**Example:** Find user with id = 75

```
Step 1: Start at root [50]
        75 > 50, go right

Step 2: At node [75]
        75 = 75, found!

Step 3: Follow pointer to data
        Get full row from table

Total: 3 operations (vs 1 million without index)
```

### Visualization: Index vs Table Scan

```
TABLE SCAN (No Index):
┌──────────────────────────────────┐
│ Row 1:  id=1,  email=...         │ ← Check
│ Row 2:  id=2,  email=...         │ ← Check
│ Row 3:  id=3,  email=...         │ ← Check
│ ...                              │
│ Row 750,123: id=750123, email=...│ ← Check (FOUND!)
│ ...                              │
│ Row 1,000,000: ...               │ ← Check
└──────────────────────────────────┘
Cost: 1,000,000 row reads

INDEX SEEK (With Index):
┌──────────────────────────────────┐
│         B-Tree Index             │
│    Root → Branch → Leaf          │
│           (3 reads)              │
│           ↓                      │
│    Points to Row 750,123         │
└──────────────────────────────────┘
Cost: 3 index reads + 1 table read = 4 total
Speedup: 250,000x faster!
```

---

## Index Types

### 1. B-Tree Index (Default)

**Best for:**
- Equality comparisons (`=`, `IN`)
- Range queries (`<`, `>`, `BETWEEN`)
- Prefix matching (`LIKE 'abc%'`)
- ORDER BY

**Example:**
```python
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100), index=True)  # B-Tree index
    created_at = Column(DateTime, index=True)
    
    __table_args__ = (
        Index('idx_email', 'email'),  # Explicit B-Tree
    )
```

**Good queries:**
```sql
-- Uses index
SELECT * FROM users WHERE email = 'john@example.com';
SELECT * FROM users WHERE email LIKE 'john%';
SELECT * FROM users WHERE created_at > '2024-01-01';
SELECT * FROM users ORDER BY created_at;

-- Does NOT use index
SELECT * FROM users WHERE email LIKE '%john%';  -- Wildcard at start
```

---

### 2. Hash Index

**Best for:**
- Exact equality comparisons ONLY
- Very fast for `=` operations
- Cannot be used for ranges or sorting

**When to use:**
- Lookup tables
- Exact match queries
- When you never need ranges

**Example:**
```python
__table_args__ = (
    Index('idx_hash_user_id', 'user_id', postgresql_using='hash'),
)
```

**Limitations:**
```sql
-- Uses hash index
SELECT * FROM sessions WHERE user_id = 123;

-- Cannot use hash index
SELECT * FROM sessions WHERE user_id > 100;  -- Range
SELECT * FROM sessions WHERE user_id IN (1,2,3);  -- Multiple values
SELECT * FROM sessions ORDER BY user_id;  -- Sorting
```

---

### 3. GIN Index (Generalized Inverted Index)

**Best for:**
- Full-text search
- Array contains operations
- JSONB queries
- Multiple values per row

**Example: Full-Text Search**
```python
from sqlalchemy.dialects.postgresql import TSVECTOR

class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200))
    description = Column(Text)
    search_vector = Column(TSVECTOR)
    
    __table_args__ = (
        Index('idx_search', 'search_vector', postgresql_using='gin'),
    )

# Query
products = session.query(Product).filter(
    Product.search_vector.match('laptop computer')
).all()
```

**Example: Array Operations**
```python
class Article(Base):
    __tablename__ = 'articles'
    
    id = Column(Integer, primary_key=True)
    tags = Column(ARRAY(String))
    
    __table_args__ = (
        Index('idx_tags', 'tags', postgresql_using='gin'),
    )

# Find articles with specific tag
articles = session.query(Article).filter(
    Article.tags.contains(['python'])
).all()
```

---

### 4. GiST Index (Generalized Search Tree)

**Best for:**
- Geometric data
- Full-text search (alternative to GIN)
- Range types
- Network addresses

**Example: Geometric Search**
```python
from geoalchemy2 import Geography

class Store(Base):
    __tablename__ = 'stores'
    
    id = Column(Integer, primary_key=True)
    location = Column(Geography('POINT'))
    
    __table_args__ = (
        Index('idx_location', 'location', postgresql_using='gist'),
    )

# Find stores within radius
stores = session.query(Store).filter(
    func.ST_DWithin(Store.location, point, 1000)  # 1km radius
).all()
```

---

### 5. BRIN Index (Block Range Index)

**Best for:**
- Very large tables
- Naturally ordered data (timestamps, IDs)
- Data that doesn't change order

**Advantages:**
- Tiny size (1000x smaller than B-Tree)
- Fast to create
- Low maintenance

**Example:**
```python
class LogEntry(Base):
    __tablename__ = 'log_entries'
    
    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime)
    
    __table_args__ = (
        Index('idx_created_brin', 'created_at', postgresql_using='brin'),
    )
```

**When to use:**
- Time-series data
- Append-only logs
- Naturally ordered data
- Tables with billions of rows

---

## Composite Indexes

### What is a Composite Index?

An index on **multiple columns** in a specific order.

```python
__table_args__ = (
    Index('idx_category_price', 'category_id', 'price'),
)
```

### The Left-Prefix Rule ⚡ CRITICAL!

**The index is useful for queries that match columns from LEFT to RIGHT.**

```
Index: (category_id, price, created_at)

Can use index:
✅ WHERE category_id = 1
✅ WHERE category_id = 1 AND price > 100
✅ WHERE category_id = 1 AND price > 100 AND created_at > '2024-01-01'

Cannot use index efficiently:
❌ WHERE price > 100  (skips leftmost column)
❌ WHERE created_at > '2024-01-01'  (skips leftmost columns)
❌ WHERE price > 100 AND created_at > '2024-01-01'  (skips leftmost)
```

### Column Order Matters!

**Example: E-commerce Product Search**

```python
# Query pattern: Filter by category, sort by price
# Most common: SELECT * FROM products 
#              WHERE category_id = X ORDER BY price;

# Good index (matches query pattern)
Index('idx_category_price', 'category_id', 'price')

# Bad index (wrong order)
Index('idx_price_category', 'price', 'category_id')
# Can't use for "WHERE category_id = 1"
```

### Rules for Column Order

**Order by:**
1. **Equality first** (`=`, `IN`)
2. **Range second** (`<`, `>`, `BETWEEN`)
3. **Sort last** (`ORDER BY`)

```python
# Query: WHERE category_id = 1 
#        AND price BETWEEN 100 AND 500
#        ORDER BY created_at DESC

# Optimal index order:
Index('idx_optimal', 
      'category_id',   # 1. Equality
      'price',         # 2. Range
      'created_at'     # 3. Sort
)
```

---

## Covering Indexes

### What is a Covering Index?

An index that contains **all columns** needed by a query.

**Benefit:** Database never touches the table! (Index-Only Scan)

### Example

```python
class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200))
    price = Column(Numeric(10, 2))
    category_id = Column(Integer)
    stock_quantity = Column(Integer)

# Query: Get product names and prices by category
# SELECT name, price FROM products WHERE category_id = 1;

# Regular index (NOT covering)
Index('idx_category', 'category_id')
# Lookup: Index → find rows → read table for name, price

# Covering index (includes all needed columns)
Index('idx_cover_category_name_price', 
      'category_id', 'name', 'price')
# Lookup: Index only! Never touches table ✨
```

### Performance Comparison

```
┌────────────────────────────────────────┐
│     COVERING INDEX PERFORMANCE         │
├────────────────────────────────────────┤
│                                        │
│  Regular Index:                        │
│    1. Read index (category_id)         │
│    2. Get row pointers                 │
│    3. Read table for name, price       │
│    Time: 15ms                          │
│                                        │
│  Covering Index:                       │
│    1. Read index (has everything!)     │
│    Time: 2ms                           │
│                                        │
│  Speedup: 7.5x faster!                 │
│                                        │
└────────────────────────────────────────┘
```

### When to Use Covering Indexes

✅ **Good candidates:**
- Frequently run queries
- Small result sets
- Queries that only need a few columns

❌ **Bad candidates:**
- SELECT * queries
- Many columns needed
- Columns change frequently

---

## Partial Indexes

### What is a Partial Index?

An index on a **subset of rows** based on a WHERE condition.

**Benefits:**
- Smaller index size
- Faster updates
- Focused on relevant data

### Example: Active Users Only

```python
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100))
    is_active = Column(Boolean, default=True)
    
    __table_args__ = (
        # Index only active users (90% of queries)
        Index('idx_active_users', 'email',
              postgresql_where=text("is_active = true")),
    )
```

**Query that uses partial index:**
```sql
-- Uses partial index
SELECT * FROM users 
WHERE email = 'john@example.com' AND is_active = true;

-- Does NOT use partial index
SELECT * FROM users 
WHERE email = 'john@example.com' AND is_active = false;
```

### Example: Recent Orders

```python
class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer)
    created_at = Column(DateTime)
    
    __table_args__ = (
        # Index only last 90 days (most queries)
        Index('idx_recent_orders', 'customer_id',
              postgresql_where=text("created_at > NOW() - INTERVAL '90 days'")),
    )
```

---

## Expression Indexes

### What is an Expression Index?

An index on a **computed value** rather than a column directly.

### Example: Case-Insensitive Search

```python
from sqlalchemy import func

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100))
    
    __table_args__ = (
        # Index on lowercase email
        Index('idx_email_lower', func.lower(email)),
    )

# Query using the expression
users = session.query(User).filter(
    func.lower(User.email) == 'john@example.com'
).all()
```

### Example: Computed Field

```python
class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    price = Column(Numeric(10, 2))
    discount_percent = Column(Numeric(5, 2))
    
    __table_args__ = (
        # Index on discounted price
        Index('idx_discounted_price',
              text('price * (1 - discount_percent / 100)')),
    )

# Query
products = session.query(Product).filter(
    Product.price * (1 - Product.discount_percent / 100) < 100
).all()
```

---

## Index Performance

### Analyzing Query Performance

**Use EXPLAIN to see if index is used:**

```python
from sqlalchemy import text

# Get query execution plan
query = session.query(User).filter(User.email == 'john@example.com')
explain_query = session.execute(
    text(f"EXPLAIN ANALYZE {query}")
)

print(explain_query.fetchall())
```

**Reading EXPLAIN output:**

```
Without Index:
Seq Scan on users (cost=0.00..18334.00 rows=1 width=40) (actual time=123.456..123.456 rows=1 loops=1)
  Filter: (email = 'john@example.com'::text)
  Rows Removed by Filter: 999999
Planning Time: 0.123 ms
Execution Time: 123.789 ms
          ↑
     TABLE SCAN - SLOW!

With Index:
Index Scan using idx_email on users (cost=0.42..8.44 rows=1 width=40) (actual time=0.012..0.013 rows=1 loops=1)
  Index Cond: (email = 'john@example.com'::text)
Planning Time: 0.089 ms
Execution Time: 0.025 ms
          ↑
     INDEX SCAN - FAST!
```

### Measuring Index Impact

```python
import time

# Without index
start = time.time()
for _ in range(1000):
    user = session.query(User).filter(
        User.email == 'test@example.com'
    ).first()
no_index_time = time.time() - start

# Add index
Index('idx_email', User.email).create(engine)

# With index
start = time.time()
for _ in range(1000):
    user = session.query(User).filter(
        User.email == 'test@example.com'
    ).first()
index_time = time.time() - start

speedup = no_index_time / index_time
print(f"Speedup: {speedup}x faster with index!")
```

---

## Index Maintenance

### Finding Unused Indexes (PostgreSQL)

```sql
SELECT
    schemaname,
    tablename,
    indexname,
    idx_scan as times_used,
    pg_size_pretty(pg_relation_size(indexrelid)) as index_size
FROM pg_stat_user_indexes
WHERE idx_scan = 0  -- Never used!
ORDER BY pg_relation_size(indexrelid) DESC;
```

### Finding Missing Indexes

```sql
-- Queries that would benefit from indexes
SELECT
    query,
    calls,
    total_time,
    mean_time
FROM pg_stat_statements
WHERE query LIKE '%WHERE%'  -- Has WHERE clause
  AND query NOT LIKE '%INDEX%'  -- But no index used
ORDER BY total_time DESC
LIMIT 20;
```

### Index Bloat

Over time, indexes can become fragmented (bloat).

**Symptoms:**
- Index size growing
- Queries getting slower
- More disk I/O

**Solution: Rebuild indexes**
```sql
-- PostgreSQL
REINDEX INDEX idx_email;
REINDEX TABLE users;

-- Or rebuild all
REINDEX DATABASE mydb;
```

### Statistics Update

Databases use statistics to choose optimal query plans.

```sql
-- Update statistics
ANALYZE users;
ANALYZE;  -- All tables
```

**When to update:**
- After bulk data changes
- After adding indexes
- Periodically (automated)

---

## Best Practices

### 1. Index Naming Convention

```python
# Good naming (clear and consistent)
Index('idx_users_email', 'email')
Index('idx_orders_customer_date', 'customer_id', 'created_at')
Index('idx_products_active_category', 'category_id',
      postgresql_where=text("is_active = true"))

# Pattern: idx_{table}_{columns}_{modifier}
```

### 2. When to Add an Index

✅ **Add index when:**
- Column used in WHERE frequently
- Column used in JOIN
- Column used in ORDER BY
- Foreign key column
- Query is slow (measured!)

❌ **Don't add index when:**
- Table is small (< 1000 rows)
- Column rarely queried
- Column frequently updated
- Too many indexes already
- Just guessing (measure first!)

### 3. Index Selectivity

**Selectivity** = How unique are the values?

```
High selectivity (GOOD for indexing):
- Email (mostly unique)
- Username (unique)
- Order ID (unique)

Low selectivity (BAD for indexing):
- Gender (2-3 values)
- Boolean flags (2 values)
- Status with few values

Rule: Index columns with high selectivity
```

### 4. Too Many Indexes is Bad

```
┌────────────────────────────────────────┐
│      WRITE PERFORMANCE vs INDEXES      │
├────────────────────────────────────────┤
│                                        │
│  0 indexes:   100% write speed        │
│  2 indexes:    90% write speed        │
│  5 indexes:    70% write speed        │
│  10 indexes:   40% write speed        │
│  20 indexes:   20% write speed        │
│                                        │
│  Each index = overhead on writes!     │
│                                        │
└────────────────────────────────────────┘
```

### 5. Common Mistakes

❌ **Indexing everything**
```python
# BAD: Every column indexed!
class User(Base):
    id = Column(Integer, primary_key=True)
    email = Column(String(100), index=True)
    first_name = Column(String(50), index=True)  # Rarely searched
    last_name = Column(String(50), index=True)   # Rarely searched
    bio = Column(Text, index=True)               # Never searched
    age = Column(Integer, index=True)            # Low selectivity
```

❌ **Wrong column order in composite index**
```python
# Query: WHERE category_id = 1 ORDER BY price
# BAD: Wrong order
Index('idx_bad', 'price', 'category_id')

# GOOD: Matches query
Index('idx_good', 'category_id', 'price')
```

❌ **Redundant indexes**
```python
# REDUNDANT!
Index('idx_email', 'email')
Index('idx_email_name', 'email', 'name')  # First column already indexed!

# Better: Just the composite index
# (Can be used for email-only queries too, left-prefix rule)
Index('idx_email_name', 'email', 'name')
```

---

## Summary: Index Decision Tree

```
Do you need an index?
    ↓
Is the query slow? (MEASURE!)
    ↓ Yes
Is the table large? (> 1000 rows)
    ↓ Yes
Is the column selective? (many unique values)
    ↓ Yes
Is it used in WHERE/JOIN/ORDER BY?
    ↓ Yes
Is the table read-heavy? (> 70% reads)
    ↓ Yes
    
✅ ADD INDEX!

What type?
    - Equality lookups → B-Tree
    - Range queries → B-Tree
    - Text search → GIN (full-text)
    - Geometric data → GiST
    - Time-series → BRIN
    
Multiple columns in WHERE?
    → Composite index (equality cols first!)
    
Only need few columns?
    → Covering index
    
Only some rows queried?
    → Partial index
    
Computed values?
    → Expression index
```

---

## Quick Reference

### Index Types Cheat Sheet

| Type | Best For | Example Use Case |
|------|----------|------------------|
| **B-Tree** | Equality, ranges, sorting | Most queries, general purpose |
| **Hash** | Exact equality only | Lookup tables, session IDs |
| **GIN** | Multi-value, full-text | Arrays, JSONB, text search |
| **GiST** | Geometric, ranges | Maps, IP addresses |
| **BRIN** | Sorted large tables | Time-series, logs |

### SQLAlchemy Syntax

```python
# Single column
Column('email', String(100), index=True)

# Named index
Index('idx_email', 'email')

# Composite
Index('idx_cat_price', 'category_id', 'price')

# Unique
Index('idx_email_unique', 'email', unique=True)

# Partial (PostgreSQL)
Index('idx_active', 'email',
      postgresql_where=text("is_active = true"))

# Expression
Index('idx_lower_email', func.lower('email'))

# Type
Index('idx_gin', 'data', postgresql_using='gin')

# Covering
Index('idx_cover', 'category_id', 'name', 'price')
```

---

## Next Steps

1. Complete the practical exercises
2. Analyze your own queries with EXPLAIN
3. Add indexes to slow queries
4. Measure the improvement
5. Remove unused indexes

**Remember:** Measure first, optimize second! 🎯

