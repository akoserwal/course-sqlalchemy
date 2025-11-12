"""
Exercise 4: Optimize for Write-Heavy Workloads

Task: Design an order processing system optimized for HIGH write volume.
Traffic: 80% writes, 20% reads. Minimize write overhead!

Time: 30 minutes
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Numeric, DateTime,
    ForeignKey, Index, event
)
from sqlalchemy.orm import declarative_base, Session
from datetime import datetime
import time

Base = declarative_base()


# ============================================================================
# OVER-INDEXED SCHEMA (Bad for writes)
# ============================================================================

class OrderOverIndexed(Base):
    """
    This table has TOO MANY indexes!
    
    Problem: Every index must be updated on INSERT/UPDATE/DELETE
    Result: Slow writes!
    """
    __tablename__ = 'orders_over_indexed'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, index=True)
    order_date = Column(DateTime, default=datetime.utcnow, index=True)
    status = Column(String(20), index=True)
    total_amount = Column(Numeric(10, 2), index=True)  # Rarely filtered?
    tax_amount = Column(Numeric(10, 2), index=True)    # Never searched!
    shipping_amount = Column(Numeric(10, 2), index=True)  # Never searched!
    payment_method = Column(String(50), index=True)   # Rarely filtered?
    
    # Composite indexes (do we need ALL of these?)
    __table_args__ = (
        Index('idx_customer_date', 'customer_id', 'order_date'),
        Index('idx_customer_status', 'customer_id', 'status'),
        Index('idx_date_status', 'order_date', 'status'),
        Index('idx_status_amount', 'status', 'total_amount'),
    )
    # Total: 7 single-column + 4 composite = 11 indexes!
    # On EVERY insert, all 11 must be updated!


# ============================================================================
# YOUR TURN: Create Write-Optimized Version
# ============================================================================

class OrderOptimized(Base):
    """
    Optimized for WRITE-HEAVY workload.
    
    YOUR TASK: Minimize indexes to speed up writes!
    
    RULES FOR WRITE-HEAVY SYSTEMS:
    1. Only index what's ABSOLUTELY necessary
    2. Foreign keys (need for joins)
    3. Fields used in critical queries
    4. Remove "nice to have" indexes
    
    THINK:
    - Which indexes are actually used?
    - Can we use table scan instead? (small table)
    - Can we defer some queries? (reports run nightly)
    - Can we use partitioning instead of indexes?
    """
    __tablename__ = 'orders_optimized'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer)  # TODO: Index or not?
    order_date = Column(DateTime, default=datetime.utcnow)  # TODO: Index or not?
    status = Column(String(20))  # TODO: Index or not?
    total_amount = Column(Numeric(10, 2))  # TODO: Index or not?
    tax_amount = Column(Numeric(10, 2))
    shipping_amount = Column(Numeric(10, 2))
    payment_method = Column(String(50))
    
    # TODO: Add ONLY essential indexes
    __table_args__ = (
        # Index('idx_customer', 'customer_id'),  # Keep? User order history
        # Index('idx_status', 'status'),  # Keep? Processing queries
    )


class OrderItemOverIndexed(Base):
    """Over-indexed order items table"""
    __tablename__ = 'order_items_over_indexed'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, index=True)
    product_id = Column(Integer, index=True)
    quantity = Column(Integer, index=True)  # Never searched!
    price = Column(Numeric(10, 2), index=True)  # Never searched!
    
    __table_args__ = (
        Index('idx_order_product', 'order_id', 'product_id'),
    )
    # Total: 5 indexes on a write-heavy table!


class OrderItemOptimized(Base):
    """Write-optimized order items table"""
    __tablename__ = 'order_items_optimized'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer)  # TODO: Index or not?
    product_id = Column(Integer)
    quantity = Column(Integer)
    price = Column(Numeric(10, 2))
    
    # TODO: Add ONLY essential indexes
    # Hint: Need to look up items by order_id (critical!)
    # Hint: product_id lookups are rare (denormalize instead?)


# ============================================================================
# Additional Write Optimization Strategies
# ============================================================================

def batch_insert_bad(session, orders_data):
    """
    BAD: Insert orders one at a time
    
    Problem: Each insert is a separate transaction
    """
    for order_data in orders_data:
        order = OrderOptimized(**order_data)
        session.add(order)
        session.commit()  # ❌ Commit each time!


def batch_insert_good(session, orders_data):
    """
    GOOD: Bulk insert with single commit
    
    YOUR TASK: Implement efficient batch insert
    
    HINTS:
    - Use bulk_save_objects() or bulk_insert_mappings()
    - Single commit at the end
    - 10-100x faster than individual inserts!
    """
    # TODO: Implement efficient batch insert
    pass


def batch_update_good(session, order_ids, new_status):
    """
    GOOD: Bulk update
    
    YOUR TASK: Update many orders efficiently
    
    HINTS:
    - Use update() with WHERE clause
    - Single query updates multiple rows
    - Much faster than loading and updating individually
    """
    # TODO: Implement efficient batch update
    pass


# ============================================================================
# Performance Testing
# ============================================================================

def test_insert_performance(engine, order_class, item_class, label):
    """Test insert performance"""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        start = time.time()
        
        # Insert 10,000 orders with items
        orders = []
        for i in range(10000):
            order = order_class(
                customer_id=i % 1000,
                status='PENDING',
                total_amount=100.00 + i,
                tax_amount=8.00,
                shipping_amount=5.00,
                payment_method='CARD'
            )
            orders.append(order)
        
        session.bulk_save_objects(orders)
        session.commit()
        
        elapsed = time.time() - start
        
        print(f"{label}:")
        print(f"   Insert time: {elapsed:.3f} seconds")
        print(f"   Rate: {10000/elapsed:.0f} inserts/sec")
        
        return elapsed


def test_update_performance(engine, order_class, label):
    """Test update performance"""
    with Session(engine) as session:
        start = time.time()
        
        # Update 5,000 orders individually (BAD)
        for i in range(5000):
            order = session.query(order_class).filter_by(id=i+1).first()
            if order:
                order.status = 'SHIPPED'
        session.commit()
        
        elapsed = time.time() - start
        
        print(f"   Update time (individual): {elapsed:.3f} seconds")
        
        # Bulk update (GOOD)
        start = time.time()
        session.query(order_class).filter(
            order_class.status == 'SHIPPED'
        ).update({
            order_class.status: 'DELIVERED'
        })
        session.commit()
        elapsed_bulk = time.time() - start
        
        print(f"   Update time (bulk): {elapsed_bulk:.3f} seconds")
        print(f"   Bulk is {elapsed/elapsed_bulk:.1f}x faster!")
        
        return elapsed


def run_comparison():
    """Compare over-indexed vs optimized"""
    
    print("=" * 60)
    print("Write Optimization Comparison")
    print("=" * 60)
    
    # Test over-indexed
    print("\n📊 Testing OVER-INDEXED schema...")
    engine_over = create_engine('sqlite:///write_over.db', echo=False)
    over_time = test_insert_performance(
        engine_over, 
        OrderOverIndexed,
        OrderItemOverIndexed,
        "OVER-INDEXED (11 indexes)"
    )
    
    # Test optimized
    print("\n📊 Testing OPTIMIZED schema...")
    engine_opt = create_engine('sqlite:///write_opt.db', echo=False)
    opt_time = test_insert_performance(
        engine_opt,
        OrderOptimized,
        OrderItemOptimized,
        "OPTIMIZED (minimal indexes)"
    )
    
    # Results
    print("\n" + "=" * 60)
    print("📈 RESULTS")
    print("=" * 60)
    print(f"Over-indexed:  {over_time:.3f}s")
    print(f"Optimized:     {opt_time:.3f}s")
    
    if opt_time < over_time:
        speedup = over_time / opt_time
        print(f"\n✅ Optimized version is {speedup:.1f}x FASTER!")
    else:
        print(f"\n⚠️  Unexpected result - check implementation")
    
    print("\n💡 Write Optimization Techniques:")
    print("   ✅ Minimize indexes (only essential ones)")
    print("   ✅ Batch operations")
    print("   ✅ Single commit per batch")
    print("   ✅ Bulk updates")
    print("   ✅ Consider partitioning for very large tables")


# ============================================================================
# Questions to Answer
# ============================================================================

"""
QUESTIONS:

1. Why do indexes slow down writes?
   ANSWER:

2. For a write-heavy system, which indexes are essential?
   ANSWER:

3. What's the difference between these?
   - Individual inserts with commits
   - Batch insert with single commit
   - bulk_save_objects()
   
   ANSWER:

4. When might you want to disable triggers/constraints temporarily?
   ANSWER:

5. What is database partitioning? How does it help writes?
   ANSWER:

6. Trade-off: Fewer indexes = faster writes but ________?
   ANSWER:

7. For write-heavy systems, when should you run reports?
   ANSWER:

"""


# ============================================================================
# Bonus Challenge
# ============================================================================

"""
BONUS CHALLENGE:

Implement table partitioning for orders by month:

orders_2024_01 (January orders)
orders_2024_02 (February orders)
etc.

Benefits:
- Smaller indexes per partition
- Can drop old partitions
- Faster inserts

In PostgreSQL:

CREATE TABLE orders (
    id SERIAL,
    order_date DATE NOT NULL,
    ...
) PARTITION BY RANGE (order_date);

CREATE TABLE orders_2024_01 PARTITION OF orders
FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

Implement this with SQLAlchemy!
"""


if __name__ == "__main__":
    run_comparison()
    
    print("\n" + "=" * 60)
    print("✅ Complete optimization tasks in OrderOptimized!")
    print("=" * 60)

