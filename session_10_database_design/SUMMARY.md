# Session 10: Database Design & Optimization - Summary

## ✅ What Was Created

This comprehensive session teaches database design fundamentals using an e-commerce website as the primary example throughout.

### 📚 Files Created

1. **`README.md`** - Session overview and structure
2. **`theory.md`** - Complete theory guide (14,000+ words!)
3. **Exercise files:**
   - `ex1_normalization.py` - Normalize a denormalized schema
   - `ex2_denormalization.py` - Strategic denormalization for performance
   - `ex3_read_optimization.py` - Optimize for read-heavy workloads
   - `ex4_write_optimization.py` - Optimize for write-heavy workloads
   - `ex5_full_design.py` - Complete e-commerce database design challenge

---

## 🎓 Key Concepts Covered

### 1. Database Normalization

**Normal Forms Explained:**
- **1NF** (First Normal Form) - Atomic values, no repeating groups
- **2NF** (Second Normal Form) - No partial dependencies  
- **3NF** (Third Normal Form) - No transitive dependencies
- **BCNF** (Boyce-Codd Normal Form) - Every determinant is a candidate key

**E-commerce Examples:**
- ❌ Bad: All order data in one table (denormalized)
- ✅ Good: Separated into customers, orders, order_items, products

### 2. Strategic Denormalization

**When to Denormalize:**
- High read volume (90%+ reads)
- Complex joins hurt performance
- Data rarely changes
- Read performance is critical

**E-commerce Examples:**
- Store `category_name` in products table (avoid JOIN)
- Store `total_amount` in orders (avoid aggregation)
- Store historical `price_at_purchase` in order_items

### 3. Read vs Write Optimization

**The Fundamental Trade-off:**
```
Read Optimization       Write Optimization
     ↓                        ↓
Many indexes            Few indexes
Denormalized           Normalized
Aggressive caching     Minimal overhead
```

**Key Rule:** Every index speeds up reads but slows down writes!

### 4. Read-Heavy Optimization

**Strategies:**
- ✅ Denormalize common joins
- ✅ Add indexes on frequently queried columns
- ✅ Create composite indexes for filter combinations
- ✅ Use covering indexes
- ✅ Implement full-text search
- ✅ Cache aggregate values

**E-commerce Product Catalog (95% reads):**
- Denormalize category_name and brand_name
- Index: name, price, category_id, brand_id
- Composite index: (category_id, price) for filtering
- Store times_ordered, avg_rating (updated nightly)
- Full-text search on name + description

### 5. Write-Heavy Optimization

**Strategies:**
- ✅ Minimize indexes (only essential ones)
- ✅ Batch operations
- ✅ Single commit per batch
- ✅ Bulk updates
- ✅ Consider partitioning

**E-commerce Order Processing (80% writes):**
- Minimal indexes: only customer_id, status
- No indexes on rarely queried fields
- Batch insert orders
- Partition by month

### 6. Indexing Strategies

**What to Index:**
- ✅ Columns in WHERE clauses
- ✅ Columns in JOIN conditions
- ✅ Columns in ORDER BY
- ✅ Foreign keys
- ✅ Frequently searched columns

**Types of Indexes:**
- **Single-column:** `Index('idx_name', 'name')`
- **Composite:** `Index('idx_category_price', 'category_id', 'price')`
- **Covering:** Includes all columns needed by query
- **Partial:** Indexes only relevant rows (e.g., active products only)
- **Expression:** Indexes computed values (e.g., `LOWER(name)`)

---

## 💡 E-commerce Case Study Highlights

### Problem: Design a database for high-traffic e-commerce site

**Requirements:**
- 100,000 products
- 1 million orders/year
- 90% reads, 10% writes
- Fast product listing, search, and filtering

### Solution Decisions:

**1. Product Table (Read-Heavy)**
```python
class Product(Base):
    id = Column(Integer, primary_key=True)
    name = Column(String(200), index=True)
    
    # Denormalized for performance
    category_id = Column(Integer, index=True)
    category_name = Column(String(100))  # Avoid JOIN!
    brand_name = Column(String(100))      # Avoid JOIN!
    
    # Aggregate fields (updated nightly)
    times_ordered = Column(Integer, default=0)
    avg_rating = Column(Numeric(3, 2))
    
    __table_args__ = (
        Index('idx_category_price', 'category_id', 'price'),
    )
```

**Why:**
- Product listings are displayed thousands of times per hour
- Eliminating JOINs = 3x faster queries
- Trade-off: Must sync when category/brand names change (rare)

**2. Order Table (Mixed Workload)**
```python
class Order(Base):
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, index=True)
    
    # Denormalized (historical record)
    customer_name = Column(String(100))
    
    # Calculated and stored
    total_amount = Column(Numeric(10, 2))
    
    __table_args__ = (
        Index('idx_customer_date', 'customer_id', 'order_date'),
    )
```

**Why:**
- Orders are historical - customer name at time of order
- Calculating total on every view is wasteful
- Composite index for order history queries

**3. Cart Table (Write-Heavy)**
```python
class Cart(Base):
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, unique=True)  # Only FK index
    # Minimal indexes!
```

**Why:**
- Users constantly modify carts
- Minimize write overhead
- Only index foreign key (required for joins)

---

## 🎯 Key Takeaways

### Design Principles

1. **Normalize first, denormalize when needed**
   - Start with 3NF
   - Measure performance
   - Denormalize bottlenecks

2. **Every optimization is a trade-off**
   - Indexes: faster reads, slower writes
   - Denormalization: faster reads, maintenance overhead
   - Caching: faster reads, staleness risk

3. **Measure, don't guess**
   - Profile actual queries
   - Test with realistic data volumes
   - Optimize based on measurements

4. **Design for your workload**
   - Read-heavy? Denormalize and index aggressively
   - Write-heavy? Normalize and minimize indexes
   - Mixed? Balance based on critical paths

### The Golden Rule

> **Optimize for your actual workload, not theoretical perfection.**

---

## 📊 Practical Exercises

### Exercise 1: Normalization (20 min)
- Start with denormalized table
- Normalize to 3NF
- Compare database size

### Exercise 2: Denormalization (20 min)
- Take normalized schema
- Strategically denormalize
- Measure query performance improvement

### Exercise 3: Read Optimization (30 min)
- Design product catalog
- Optimize for read-heavy workload
- Test 6 common queries
- Compare basic vs optimized (expect 2-5x speedup)

### Exercise 4: Write Optimization (30 min)
- Design order processing system
- Minimize indexes
- Test insert performance
- Compare over-indexed vs optimized

### Exercise 5: Complete Design (45 min)
- Design full e-commerce database
- Make all normalization/denormalization decisions
- Add appropriate indexes
- Document trade-offs

---

## 🚀 Real-World Application

### When to Apply These Techniques

**Startup (< 10K users):**
- Keep it simple
- Normalize properly
- Basic indexes
- Premature optimization is evil!

**Growth Phase (10K - 100K users):**
- Start measuring
- Add indexes based on slow query log
- Denormalize obvious bottlenecks
- Consider read replicas

**Scale Phase (100K+ users):**
- Aggressive optimization
- Strategic denormalization
- Partitioning
- Caching layer
- Read replicas

### Common Mistakes to Avoid

❌ **Over-indexing**
- Every column has an index
- Slows down writes unnecessarily

❌ **Premature denormalization**
- Denormalizing before measuring
- Creates maintenance burden

❌ **Ignoring maintenance costs**
- Denormalized data needs syncing
- Indexes need updating

❌ **One-size-fits-all approach**
- Same strategy for all tables
- Ignore workload differences

✅ **Best Practice:**
- Measure first
- Optimize critical paths
- Document trade-offs
- Monitor continuously

---

## 🔗 Integration with Course

This session builds on:
- **Session 5-6:** Understanding relationships and queries
- **Session 7:** Transaction management
- **Session 8:** Performance basics (N+1 problem)

This session prepares you for:
- **Real-World Projects:** Apply these techniques
- **Production systems:** Make informed design decisions

---

## 📚 Additional Resources

**Further Reading:**
- Database Normalization: https://www.postgresql.org/docs/current/ddl.html
- Index Types: https://www.postgresql.org/docs/current/indexes-types.html
- SQLAlchemy Performance: https://docs.sqlalchemy.org/en/14/faq/performance.html

**Next Steps:**
1. Complete all 5 exercises
2. Apply to real-world projects
3. Measure the impact
4. Share your results!

---

## 🎓 Learning Outcomes

After completing this session, you can:

✅ Explain all normal forms with examples  
✅ Know when to normalize vs denormalize  
✅ Design for read-heavy workloads  
✅ Design for write-heavy workloads  
✅ Create effective indexing strategies  
✅ Make informed performance trade-offs  
✅ Design production-ready databases  

**You're now ready to design efficient, scalable databases!** 🚀

