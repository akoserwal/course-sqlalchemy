"""
Exercise 1: Index Performance Comparison

Task: Experience the dramatic performance difference between
table scans and indexed lookups.

Time: 20 minutes
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Index, text
from sqlalchemy.orm import declarative_base, Session
from datetime import datetime
import time
import random

Base = declarative_base()


# ============================================================================
# Models
# ============================================================================

class UserNoIndex(Base):
    """User table WITHOUT index on email"""
    __tablename__ = 'users_no_index'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100))  # NO INDEX!
    username = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)


class UserWithIndex(Base):
    """User table WITH index on email"""
    __tablename__ = 'users_with_index'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100), index=True)  # INDEXED!
    username = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)


# ============================================================================
# Setup Data
# ============================================================================

def create_test_data(engine, model_class, num_rows=100000):
    """Create test data"""
    print(f"\n📦 Creating {num_rows:,} rows...")
    
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        users = []
        for i in range(num_rows):
            user = model_class(
                email=f'user{i}@example.com',
                username=f'user{i}'
            )
            users.append(user)
            
            # Bulk insert in batches
            if len(users) >= 10000:
                session.bulk_save_objects(users)
                users = []
                print(f"   Inserted {i+1:,} rows...")
        
        if users:
            session.bulk_save_objects(users)
        
        session.commit()
    
    print(f"✅ Created {num_rows:,} rows")


# ============================================================================
# Performance Tests
# ============================================================================

def test_lookup_performance(session, model_class, label):
    """Test single lookup performance"""
    print(f"\n🔍 Testing: {label}")
    
    # Warm up
    session.query(model_class).first()
    
    # Test lookups
    test_emails = [f'user{i}@example.com' for i in [1000, 5000, 10000, 50000, 90000]]
    
    start = time.time()
    for email in test_emails:
        user = session.query(model_class).filter(
            model_class.email == email
        ).first()
    elapsed = time.time() - start
    
    avg_time = elapsed / len(test_emails)
    
    print(f"   Total time: {elapsed:.3f} seconds")
    print(f"   Average per lookup: {avg_time*1000:.2f} ms")
    
    return elapsed


def test_range_query(session, model_class, label):
    """Test range query performance"""
    print(f"\n📊 Testing range query: {label}")
    
    start = time.time()
    users = session.query(model_class).filter(
        model_class.id.between(10000, 20000)
    ).all()
    elapsed = time.time() - start
    
    print(f"   Found {len(users)} users")
    print(f"   Time: {elapsed:.3f} seconds")
    
    return elapsed


def test_order_by(session, model_class, label):
    """Test ORDER BY performance"""
    print(f"\n🔢 Testing ORDER BY: {label}")
    
    start = time.time()
    users = session.query(model_class).order_by(
        model_class.email
    ).limit(100).all()
    elapsed = time.time() - start
    
    print(f"   Retrieved {len(users)} users")
    print(f"   Time: {elapsed:.3f} seconds")
    
    return elapsed


def show_explain_plan(session, model_class, label):
    """Show query execution plan"""
    print(f"\n📋 Execution Plan: {label}")
    print("-" * 60)
    
    # Create query
    query = session.query(model_class).filter(
        model_class.email == 'user5000@example.com'
    )
    
    # Get EXPLAIN (SQLite version)
    try:
        explain = session.execute(
            text(f"EXPLAIN QUERY PLAN {query}")
        )
        for row in explain:
            print(f"   {row}")
    except:
        # Fallback for databases that don't support EXPLAIN QUERY PLAN
        print("   (EXPLAIN not supported)")


# ============================================================================
# Main Comparison
# ============================================================================

def run_comparison():
    """Compare no-index vs indexed performance"""
    
    print("=" * 60)
    print("Index Performance Comparison")
    print("=" * 60)
    
    NUM_ROWS = 100000
    
    # ========================================
    # Test WITHOUT index
    # ========================================
    print("\n" + "=" * 60)
    print("TEST 1: WITHOUT INDEX")
    print("=" * 60)
    
    engine_no_idx = create_engine('sqlite:///no_index.db', echo=False)
    create_test_data(engine_no_idx, UserNoIndex, NUM_ROWS)
    
    with Session(engine_no_idx) as session:
        no_idx_lookup = test_lookup_performance(session, UserNoIndex, "No Index")
        no_idx_range = test_range_query(session, UserNoIndex, "No Index")
        no_idx_order = test_order_by(session, UserNoIndex, "No Index")
        show_explain_plan(session, UserNoIndex, "No Index")
    
    # ========================================
    # Test WITH index
    # ========================================
    print("\n" + "=" * 60)
    print("TEST 2: WITH INDEX")
    print("=" * 60)
    
    engine_idx = create_engine('sqlite:///with_index.db', echo=False)
    create_test_data(engine_idx, UserWithIndex, NUM_ROWS)
    
    with Session(engine_idx) as session:
        idx_lookup = test_lookup_performance(session, UserWithIndex, "With Index")
        idx_range = test_range_query(session, UserWithIndex, "With Index")
        idx_order = test_order_by(session, UserWithIndex, "With Index")
        show_explain_plan(session, UserWithIndex, "With Index")
    
    # ========================================
    # Results
    # ========================================
    print("\n" + "=" * 60)
    print("📈 RESULTS SUMMARY")
    print("=" * 60)
    
    print(f"\nLookup Performance:")
    print(f"   Without index: {no_idx_lookup:.3f}s")
    print(f"   With index:    {idx_lookup:.3f}s")
    if no_idx_lookup > idx_lookup:
        speedup = no_idx_lookup / idx_lookup
        print(f"   ✅ {speedup:.1f}x FASTER with index!")
    
    print(f"\nRange Query Performance:")
    print(f"   Without index: {no_idx_range:.3f}s")
    print(f"   With index:    {idx_range:.3f}s")
    if no_idx_range > idx_range:
        speedup = no_idx_range / idx_range
        print(f"   ✅ {speedup:.1f}x FASTER with index!")
    
    print(f"\nORDER BY Performance:")
    print(f"   Without index: {no_idx_order:.3f}s")
    print(f"   With index:    {idx_order:.3f}s")
    if no_idx_order > idx_order:
        speedup = no_idx_order / idx_order
        print(f"   ✅ {speedup:.1f}x FASTER with index!")
    
    print("\n💡 Key Insights:")
    print("   • Indexes dramatically speed up WHERE clauses")
    print("   • Indexes help ORDER BY operations")
    print("   • Larger tables = bigger performance gain")
    print("   • Trade-off: Slightly slower inserts")


# ============================================================================
# Questions to Answer
# ============================================================================

"""
QUESTIONS:

1. What was the speedup for lookups with an index?
   ANSWER:

2. Why does the index help with ORDER BY?
   ANSWER:

3. What's the difference between "Seq Scan" and "Index Scan" in EXPLAIN?
   ANSWER:

4. When does a table scan become a performance problem?
   ANSWER:

5. What's the cost of adding an index?
   ANSWER:

"""


# ============================================================================
# Bonus Challenge
# ============================================================================

"""
BONUS CHALLENGE:

Test with different table sizes:
- 1,000 rows
- 10,000 rows
- 100,000 rows
- 1,000,000 rows

Questions:
1. At what size does the index start making a big difference?
2. Is the speedup linear or exponential?
3. How does insert performance change?

Hint: Small tables might be faster WITHOUT indexes!
"""


if __name__ == "__main__":
    run_comparison()
    
    print("\n" + "=" * 60)
    print("✅ Exercise Complete!")
    print("=" * 60)
    print("\n🎓 Key Takeaway:")
    print("   Indexes can make queries 10-1000x faster!")
    print("   But they're not free - they cost disk space and write performance.")

