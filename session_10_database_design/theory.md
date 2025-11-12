# Database Design & Optimization Fundamentals

## Table of Contents

1. [Introduction](#introduction)
2. [Database Normalization](#database-normalization)
3. [Denormalization](#denormalization)
4. [Read vs Write Trade-offs](#read-vs-write-trade-offs)
5. [Optimizing for Reads](#optimizing-for-reads)
6. [Optimizing for Writes](#optimizing-for-writes)
7. [E-commerce Case Study](#e-commerce-case-study)
8. [Advanced Techniques](#advanced-techniques)

---

## Introduction

Database design is about making **informed trade-offs**. There's no "perfect" design - only designs that are optimized for specific use cases.

### The Golden Rule

> **Optimize for your actual workload, not theoretical perfection.**

### Key Questions to Ask

1. **What's your read-to-write ratio?**
   - 90% reads, 10% writes? → Optimize for reads
   - 50/50? → Balanced approach
   - Mostly writes? → Optimize for writes

2. **What's your data volume?**
   - Small dataset? → Simple design works
   - Millions of rows? → Need optimization
   - Billions? → Need partitioning

3. **What are your performance requirements?**
   - Sub-millisecond? → Aggressive caching
   - Sub-second? → Good indexing
   - Seconds OK? → Simple design

---

## Database Normalization

### What is Normalization?

**Normalization** is the process of organizing data to:
- Eliminate redundancy
- Ensure data integrity
- Make updates easier
- Prevent anomalies

### The Normal Forms

```
┌─────────────────────────────────────────────┐
│         NORMALIZATION LEVELS                │
├─────────────────────────────────────────────┤
│                                             │
│  1NF - Atomic values, no repeating groups   │
│   ↓                                         │
│  2NF - No partial dependencies              │
│   ↓                                         │
│  3NF - No transitive dependencies           │
│   ↓                                         │
│  BCNF - Every determinant is a candidate key│
│                                             │
└─────────────────────────────────────────────┘
```

---

### First Normal Form (1NF)

**Rules:**
1. Each column contains atomic (indivisible) values
2. Each column contains values of a single type
3. Each column has a unique name
4. Order doesn't matter

#### ❌ Violates 1NF

```sql
CREATE TABLE orders (
    order_id INT,
    customer_name VARCHAR(100),
    products VARCHAR(500),  -- "Laptop, Mouse, Keyboard"
    prices VARCHAR(100)      -- "1000, 25, 75"
);
```

**Problems:**
- `products` contains multiple values
- `prices` contains multiple values
- Can't query individual products
- Can't enforce constraints

#### ✅ Complies with 1NF

```sql
CREATE TABLE orders (
    order_id INT,
    customer_name VARCHAR(100)
);

CREATE TABLE order_items (
    order_item_id INT,
    order_id INT,
    product_name VARCHAR(100),
    price DECIMAL(10,2)
);
```

---

### Second Normal Form (2NF)

**Rules:**
1. Must be in 1NF
2. No partial dependencies (all non-key attributes depend on the ENTIRE primary key)

**Only matters when you have a composite primary key!**

#### ❌ Violates 2NF

```sql
CREATE TABLE order_items (
    order_id INT,
    product_id INT,
    product_name VARCHAR(100),    -- Depends only on product_id
    product_price DECIMAL(10,2),  -- Depends only on product_id
    quantity INT,
    PRIMARY KEY (order_id, product_id)
);
```

**Problem:** `product_name` and `product_price` depend only on `product_id`, not on the full key `(order_id, product_id)`.

#### ✅ Complies with 2NF

```sql
CREATE TABLE products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(100),
    product_price DECIMAL(10,2)
);

CREATE TABLE order_items (
    order_id INT,
    product_id INT,
    quantity INT,
    PRIMARY KEY (order_id, product_id)
);
```

---

### Third Normal Form (3NF)

**Rules:**
1. Must be in 2NF
2. No transitive dependencies (non-key attributes depend only on the primary key, not on other non-key attributes)

#### ❌ Violates 3NF

```sql
CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    customer_name VARCHAR(100),     -- Depends on customer_id
    customer_email VARCHAR(100),    -- Depends on customer_id
    order_date DATE
);
```

**Problem:** `customer_name` and `customer_email` depend on `customer_id`, not directly on `order_id`.

#### ✅ Complies with 3NF

```sql
CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    customer_name VARCHAR(100),
    customer_email VARCHAR(100)
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    order_date DATE
);
```

---

### Boyce-Codd Normal Form (BCNF)

**Rule:** Every determinant must be a candidate key.

**In simpler terms:** If A determines B, then A should be a candidate key.

#### Example

```sql
-- Student can register for multiple courses
-- Each course has one instructor
-- Instructor teaches only one course (simplified)

-- Violates BCNF if instructor determines course
CREATE TABLE enrollments (
    student_id INT,
    course_id INT,
    instructor_id INT,
    PRIMARY KEY (student_id, course_id)
);

-- Better (BCNF compliant)
CREATE TABLE instructors_courses (
    instructor_id INT PRIMARY KEY,
    course_id INT
);

CREATE TABLE enrollments (
    student_id INT,
    instructor_id INT,
    PRIMARY KEY (student_id, instructor_id)
);
```

---

## E-commerce Example: Normalization Journey

### Initial (Unnormalized) Design

```sql
-- Everything in one table!
CREATE TABLE orders_denormalized (
    order_id INT,
    order_date DATE,
    customer_name VARCHAR(100),
    customer_email VARCHAR(100),
    customer_address TEXT,
    product_names TEXT,        -- "Laptop;Mouse;Keyboard"
    product_prices TEXT,       -- "1000;25;75"
    quantities TEXT,           -- "1;2;1"
    total_amount DECIMAL(10,2)
);
```

**Problems:**
- ❌ Violates 1NF (repeating groups)
- ❌ Data redundancy
- ❌ Update anomalies
- ❌ Insertion anomalies
- ❌ Deletion anomalies

---

### 1NF: Atomic Values

```sql
CREATE TABLE orders_1nf (
    order_id INT,
    order_date DATE,
    customer_name VARCHAR(100),
    customer_email VARCHAR(100),
    customer_address TEXT,
    product_name VARCHAR(100),
    product_price DECIMAL(10,2),
    quantity INT,
    line_total DECIMAL(10,2)
);
```

**Better, but still problems:**
- ❌ Customer data repeated for each product
- ❌ Update anomalies (change customer email in multiple rows)

---

### 2NF & 3NF: Proper Separation

```sql
-- Customers table
CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    address TEXT
);

-- Products table
CREATE TABLE products (
    product_id INT PRIMARY KEY,
    name VARCHAR(100),
    price DECIMAL(10,2),
    stock_quantity INT
);

-- Orders table
CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    order_date DATE,
    total_amount DECIMAL(10,2),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Order items table
CREATE TABLE order_items (
    order_item_id INT PRIMARY KEY,
    order_id INT,
    product_id INT,
    quantity INT,
    price_at_purchase DECIMAL(10,2),  -- Historical price!
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
```

**Benefits:**
- ✅ No redundancy
- ✅ Easy updates
- ✅ Data integrity
- ✅ Flexible queries

**Trade-offs:**
- ⚠️ More joins needed
- ⚠️ More complex queries
- ⚠️ Potentially slower reads

---

## Denormalization

### What is Denormalization?

**Denormalization** is the intentional introduction of redundancy to improve read performance.

### When to Denormalize

✅ **Good reasons:**
1. Very high read volume
2. Complex joins hurt performance
3. Data rarely changes
4. Read performance is critical
5. Acceptable to have slightly stale data

❌ **Bad reasons:**
1. "It seems simpler"
2. Don't understand normalization
3. Premature optimization
4. No performance measurements

### Denormalization Strategies

#### 1. Calculated/Derived Fields

**Instead of:**
```sql
-- Calculate total every time
SELECT order_id, SUM(quantity * price_at_purchase) as total
FROM order_items
GROUP BY order_id;
```

**Denormalize:**
```sql
CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    order_date DATE,
    total_amount DECIMAL(10,2)  -- Stored, not calculated
);
```

**Maintain with triggers or application logic.**

---

#### 2. Copying Foreign Key Data

**Instead of:**
```sql
-- Need customer name? Join every time
SELECT o.order_id, c.name
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id;
```

**Denormalize:**
```sql
CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    customer_name VARCHAR(100),  -- Denormalized!
    order_date DATE
);
```

**Use when:**
- Data rarely changes (names don't change often)
- Join is expensive
- Reads heavily outnumber writes

---

#### 3. Materialized Views

Create pre-computed summaries:

```sql
-- Expensive query (runs often)
SELECT 
    p.product_id,
    p.name,
    COUNT(oi.order_item_id) as times_ordered,
    SUM(oi.quantity) as total_quantity_sold,
    AVG(oi.price_at_purchase) as avg_sell_price
FROM products p
LEFT JOIN order_items oi ON p.product_id = oi.product_id
GROUP BY p.product_id, p.name;

-- Create materialized view
CREATE MATERIALIZED VIEW product_statistics AS
SELECT /* ... same query ... */;

-- Refresh periodically (e.g., nightly)
REFRESH MATERIALIZED VIEW product_statistics;
```

---

## Read vs Write Trade-offs

### Understanding the Trade-off

```
┌─────────────────────────────────────────────┐
│         READ vs WRITE SPECTRUM              │
├─────────────────────────────────────────────┤
│                                             │
│  Write-Optimized              Read-Optimized│
│       ↓                              ↓      │
│   Few indexes                  Many indexes │
│   Normalized                   Denormalized │
│   No caching                   Aggressive   │
│                                   caching    │
│                                             │
└─────────────────────────────────────────────┘
```

### The Fundamental Truth

**Every index speeds up reads but slows down writes.**

Why?
- **Read**: Index helps find data quickly
- **Write**: Must update the index (INSERT, UPDATE, DELETE)

---

## Optimizing for Reads

### Strategy 1: Denormalize Common Joins

**E-commerce Example:**

```python
# BEFORE: Normalized (3 joins for order display)
class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    
# Need 3 tables to display order:
# - orders table
# - customers table (for name)
# - order_items table (for products)

# AFTER: Denormalized (1 table lookup)
class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    customer_name = Column(String(100))      # Denormalized!
    customer_email = Column(String(100))     # Denormalized!
    item_count = Column(Integer)             # Denormalized!
    total_amount = Column(Numeric(10, 2))    # Denormalized!
```

**Result:**
- ✅ 75% fewer queries
- ✅ No joins needed
- ⚠️ Must keep in sync

---

### Strategy 2: Strategic Indexing

#### Index Selection Rules

**Index columns that are:**
1. Used in WHERE clauses
2. Used in JOIN conditions
3. Used in ORDER BY
4. Foreign keys
5. Frequently searched

**Example:**

```python
class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), index=True)        # Searched often
    category_id = Column(Integer, ForeignKey('categories.id'), index=True)
    price = Column(Numeric(10, 2), index=True)    # Filtered often
    created_at = Column(DateTime, index=True)     # Sorted often
    
    # Composite index for common query
    __table_args__ = (
        Index('idx_category_price', 'category_id', 'price'),
    )
```

**Query that benefits:**
```python
# Fast with composite index
products = session.query(Product)\
    .filter(Product.category_id == 5)\
    .filter(Product.price < 100)\
    .all()
```

---

### Strategy 3: Covering Indexes

**Covering index** = Index contains all columns needed by query.

```python
# Query: Get product names and prices by category
products = session.query(Product.name, Product.price)\
    .filter(Product.category_id == 5)\
    .all()

# Create covering index
Index('idx_cover_category_name_price', 
      'category_id', 'name', 'price')
```

**Result:** Database never touches the table - gets everything from index!

---

### Strategy 4: Read Replicas

For very high read volume:

```
┌──────────┐        Writes        ┌──────────┐
│  App     │ ──────────────────→  │  Master  │
│  Server  │                      │  (Write) │
└──────────┘                      └─────┬────┘
     │                                  │
     │                            Replication
     │                                  │
     │         Reads              ┌─────▼────┐
     └─────────────────────────→  │  Replica │
                                  │  (Read)  │
                                  └──────────┘
```

---

## Optimizing for Writes

### Strategy 1: Minimize Indexes

**Each index = overhead on writes**

```python
# BAD: Too many indexes (if write-heavy)
class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), index=True)
    description = Column(Text, index=True)      # Rarely searched?
    sku = Column(String(50), index=True)
    price = Column(Numeric(10, 2), index=True)
    cost = Column(Numeric(10, 2), index=True)   # Rarely filtered?
    weight = Column(Numeric(10, 2), index=True) # Rarely used?

# GOOD: Only essential indexes
class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), index=True)      # Often searched
    sku = Column(String(50), unique=True, index=True)  # Business key
    price = Column(Numeric(10, 2))              # No index
    cost = Column(Numeric(10, 2))               # No index
    weight = Column(Numeric(10, 2))             # No index
```

---

### Strategy 2: Batch Operations

**Bad:**
```python
# 1000 individual inserts
for product_data in product_list:
    product = Product(**product_data)
    session.add(product)
    session.commit()  # ❌ Commit each time!
```

**Good:**
```python
# Batch insert
products = [Product(**data) for data in product_list]
session.bulk_save_objects(products)
session.commit()  # ✅ One commit
```

**Result:** 10-100x faster!

---

### Strategy 3: Defer Constraint Checking

**For bulk operations:**

```sql
-- Disable triggers temporarily
ALTER TABLE products DISABLE TRIGGER ALL;

-- Bulk insert
COPY products FROM 'products.csv';

-- Re-enable
ALTER TABLE products ENABLE TRIGGER ALL;
```

---

### Strategy 4: Partitioning

For very large tables, partition by date or range:

```python
# Partition orders by month
class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    order_date = Column(Date, nullable=False)
    
    __table_args__ = (
        # PostgreSQL partitioning
        {
            'postgresql_partition_by': 'RANGE (order_date)',
        }
    )

# Create partitions
# orders_2024_01 for January
# orders_2024_02 for February
# etc.
```

**Benefits:**
- Faster inserts (smaller indexes per partition)
- Can drop old partitions
- Queries can skip partitions

---

## E-commerce Case Study

Let's design a complete e-commerce database, making informed decisions.

### Requirements

1. **Traffic:** 90% reads, 10% writes
2. **Scale:** 1M products, 10M orders/year
3. **Critical Paths:**
   - Product listing (fast!)
   - Product search (fast!)
   - Order creation (moderate)
   - Order history (fast!)

---

### Decision 1: Product Catalog

**Normalized Design (3NF):**

```python
class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String(200))
    category_id = Column(Integer, ForeignKey('categories.id'))
    brand_id = Column(Integer, ForeignKey('brands.id'))
    price = Column(Numeric(10, 2))

class Category(Base):
    __tablename__ = 'categories'
    id = Column(Integer, primary_key=True)
    name = Column(String(100))

class Brand(Base):
    __tablename__ = 'brands'
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
```

**Problem:** Product listing requires 2 joins.

**Optimized Design (Denormalized):**

```python
class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String(200), index=True)
    category_id = Column(Integer, ForeignKey('categories.id'), index=True)
    category_name = Column(String(100))  # Denormalized!
    brand_id = Column(Integer, ForeignKey('brands.id'), index=True)
    brand_name = Column(String(100))     # Denormalized!
    price = Column(Numeric(10, 2), index=True)
    
    # Composite index for common queries
    __table_args__ = (
        Index('idx_category_price', 'category_id', 'price'),
        Index('idx_brand_price', 'brand_id', 'price'),
    )
```

**Result:**
- ✅ No joins for listing
- ✅ Fast filtering
- ⚠️ Update category/brand name → update products (rare)

---

### Decision 2: Order Totals

**Option A: Calculate Always**
```python
# Calculate on every load
order_total = sum(item.price * item.quantity for item in order.items)
```

**Option B: Store Denormalized**
```python
class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    total_amount = Column(Numeric(10, 2))  # Stored!
```

**Decision:** Store it (Option B)
- Reads >> Writes
- Eliminates expensive aggregation
- Easy to maintain (calculate once on create)

---

### Decision 3: Product Search

**Requirement:** Full-text search on product name and description.

**Solution:**
```python
class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String(200))
    description = Column(Text)
    search_vector = Column(TSVECTOR)  # PostgreSQL full-text search
    
    __table_args__ = (
        Index('idx_search', 'search_vector', postgresql_using='gin'),
    )
```

**Maintain with trigger:**
```sql
CREATE TRIGGER update_search_vector
BEFORE INSERT OR UPDATE ON products
FOR EACH ROW EXECUTE FUNCTION
tsvector_update_trigger(search_vector, 'pg_catalog.english', name, description);
```

---

### Final Optimized Schema

```python
class Product(Base):
    """Read-optimized product table"""
    __tablename__ = 'products'
    
    # Primary data
    id = Column(Integer, primary_key=True)
    sku = Column(String(50), unique=True, index=True)
    name = Column(String(200), index=True)
    description = Column(Text)
    price = Column(Numeric(10, 2), index=True)
    stock_quantity = Column(Integer)
    
    # Denormalized for read performance
    category_id = Column(Integer, index=True)
    category_name = Column(String(100))  # Denormalized
    brand_id = Column(Integer, index=True)
    brand_name = Column(String(100))     # Denormalized
    
    # Denormalized statistics (updated nightly)
    times_ordered = Column(Integer, default=0)
    total_revenue = Column(Numeric(15, 2), default=0)
    avg_rating = Column(Numeric(3, 2))
    
    # Search
    search_vector = Column(TSVECTOR)
    
    # Indexes
    __table_args__ = (
        Index('idx_category_price', 'category_id', 'price'),
        Index('idx_brand_price', 'brand_id', 'price'),
        Index('idx_search', 'search_vector', postgresql_using='gin'),
        Index('idx_popularity', 'times_ordered', 'avg_rating'),
    )


class Order(Base):
    """Write-optimized order table (partitioned by date)"""
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, index=True)
    
    # Denormalized for fast display
    customer_name = Column(String(100))
    customer_email = Column(String(100))
    
    # Calculated once and stored
    subtotal = Column(Numeric(10, 2))
    tax_amount = Column(Numeric(10, 2))
    shipping_amount = Column(Numeric(10, 2))
    total_amount = Column(Numeric(10, 2), index=True)
    
    # Metadata
    order_date = Column(DateTime, index=True)
    status = Column(String(20), index=True)
    
    # Minimal indexes (write-heavy table)
    __table_args__ = (
        Index('idx_customer_date', 'customer_id', 'order_date'),
        Index('idx_status_date', 'status', 'order_date'),
    )


class OrderItem(Base):
    """Minimal indexes for write performance"""
    __tablename__ = 'order_items'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, index=True)  # Only FK index
    product_id = Column(Integer)
    
    # Store historical data
    product_name = Column(String(200))
    price_at_purchase = Column(Numeric(10, 2))
    quantity = Column(Integer)
    
    # No extra indexes! This is write-heavy
```

---

## Advanced Techniques

### 1. Partial Indexes

Index only relevant rows:

```python
# Only index active products
Index('idx_active_products', 'name', 
      postgresql_where=text("is_active = true"))
```

**Benefits:**
- Smaller index
- Faster writes
- Faster index scans

---

### 2. Expression Indexes

Index computed values:

```python
# Index lowercase name for case-insensitive search
Index('idx_name_lower', func.lower(Product.name))
```

---

### 3. Index-Only Scans

Design indexes to avoid table access:

```python
# Common query: List products with name, price, category
Index('idx_cover', 'category_id', 'name', 'price')

# Query uses only the index!
products = session.query(
    Product.name, 
    Product.price
).filter(Product.category_id == 5).all()
```

---

## Summary: Design Checklist

### ✅ Design Phase
- [ ] Understand your read/write ratio
- [ ] Identify critical queries
- [ ] Start with normalized design (3NF)
- [ ] Identify expensive joins
- [ ] Decide what to denormalize

### ✅ Implementation Phase
- [ ] Add indexes for foreign keys
- [ ] Add indexes for WHERE/ORDER BY columns
- [ ] Create composite indexes for common queries
- [ ] Consider partial indexes
- [ ] Avoid over-indexing

### ✅ Optimization Phase
- [ ] Profile actual queries
- [ ] Measure before optimizing
- [ ] Add covering indexes where beneficial
- [ ] Consider read replicas
- [ ] Monitor index usage

### ✅ Maintenance Phase
- [ ] Remove unused indexes
- [ ] Update statistics regularly
- [ ] Monitor slow queries
- [ ] Adjust as workload changes

---

## Key Takeaways

1. **Normalize first, denormalize when needed**
2. **Every optimization is a trade-off**
3. **Measure, don't guess**
4. **Indexes help reads, hurt writes**
5. **Denormalization helps reads, hurts writes**
6. **Design for your actual workload**
7. **Read-heavy? Denormalize and index**
8. **Write-heavy? Normalize and minimize indexes**

---

## Next Steps

1. Work through the practical exercises
2. Profile your queries
3. Apply these techniques to your projects
4. Measure the impact
5. Iterate and improve

**Remember:** Perfect is the enemy of good. Start simple, optimize when needed! 🚀

