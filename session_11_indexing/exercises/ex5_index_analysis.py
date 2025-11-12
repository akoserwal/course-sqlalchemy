"""
Exercise 5: Index Analysis & Optimization

Task: Learn to analyze queries and identify missing or unused indexes.

Time: 30 minutes
"""

from sqlalchemy import create_engine, Column, Integer, String, Numeric, DateTime, Index, text
from sqlalchemy.orm import declarative_base, Session
from datetime import datetime
import time

Base = declarative_base()


# ============================================================================
# Model with Mixed Indexing
# ============================================================================

class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), index=True)
    category_id = Column(Integer, index=True)
    brand_id = Column(Integer)  # Missing index?
    price = Column(Numeric(10, 2))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Potentially unused index
    __table_args__ = (
        Index('idx_name_category', 'name', 'category_id'),  # Redundant?
    )


# ============================================================================
# Analysis Functions
# ============================================================================

def analyze_slow_queries(session):
    """Identify slow queries"""
    print("\n" + "=" * 60)
    print("SLOW QUERY ANALYSIS")
    print("=" * 60)
    
    queries = [
        ("Filter by name", 
         lambda: session.query(Product).filter(Product.name == 'Product 100').all()),
        
        ("Filter by category",
         lambda: session.query(Product).filter(Product.category_id == 5).all()),
        
        ("Filter by brand (NO INDEX!)",
         lambda: session.query(Product).filter(Product.brand_id == 10).all()),
        
        ("Range on created_at",
         lambda: session.query(Product).filter(Product.created_at > datetime(2024, 1, 1)).all()),
        
        ("Complex: category + price (MISSING COMPOSITE)",
         lambda: session.query(Product).filter(
             Product.category_id == 5,
             Product.price.between(100, 500)
         ).all()),
    ]
    
    print("\n📊 Query Performance:")
    results = []
    
    for name, query_func in queries:
        start = time.time()
        for _ in range(10):
            query_func()
        elapsed = time.time() - start
        
        results.append((name, elapsed))
        status = "⚠️ SLOW" if elapsed > 0.5 else "✅ OK"
        print(f"   {status} {name:40s} {elapsed:.3f}s")
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    
    if results[2][1] > 0.5:  # Brand query
        print("   ❌ Missing index on brand_id")
        print("      ADD: Index('idx_brand', 'brand_id')")
    
    if results[4][1] > 0.5:  # Complex query
        print("   ❌ Missing composite index for category + price")
        print("      ADD: Index('idx_category_price', 'category_id', 'price')")


def find_redundant_indexes():
    """Identify potentially redundant indexes"""
    print("\n" + "=" * 60)
    print("REDUNDANT INDEX ANALYSIS")
    print("=" * 60)
    
    print("\n🔍 Current indexes:")
    print("   1. idx_name (name)")
    print("   2. idx_category_id (category_id)")
    print("   3. idx_created_at (created_at)")
    print("   4. idx_name_category (name, category_id)")
    
    print("\n❓ Analysis:")
    print("   • Index #4 (name, category_id) makes Index #1 (name) redundant!")
    print("   • Left-prefix rule: (name, category_id) can be used for name-only queries")
    
    print("\n💡 RECOMMENDATION:")
    print("   ❌ DROP idx_name (redundant)")
    print("   ✅ KEEP idx_name_category (covers both cases)")


def test_index_usage():
    """Test which queries use indexes"""
    print("\n" + "=" * 60)
    print("INDEX USAGE ANALYSIS")
    print("=" * 60)
    
    engine = create_engine('sqlite:///analysis.db', echo=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    # Create data
    with Session(engine) as session:
        products = [
            Product(
                name=f'Product {i}',
                category_id=(i % 10) + 1,
                brand_id=(i % 20) + 1,
                price=10.0 + i,
            )
            for i in range(50000)
        ]
        session.bulk_save_objects(products)
        session.commit()
    
    # Analyze
    with Session(engine) as session:
        analyze_slow_queries(session)
    
    find_redundant_indexes()


# ============================================================================
# Practice Exercise
# ============================================================================

def practice_exercise():
    """YOUR TURN: Optimize this table!"""
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISE")
    print("=" * 60)
    
    print("""
Given this table and queries:

class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer)
    status = Column(String(20))
    total_amount = Column(Numeric(10, 2))
    created_at = Column(DateTime)

Common queries:
1. WHERE customer_id = X (very common)
2. WHERE customer_id = X AND status = 'PENDING' (common)
3. WHERE created_at > DATE ORDER BY created_at DESC (common)
4. WHERE total_amount > 1000 (rare)

YOUR TASK: What indexes would you add?

ANSWER:
1. _______________________________________________
2. _______________________________________________
3. _______________________________________________

WHY? (Justify each index)
_______________________________________________
_______________________________________________
_______________________________________________

What indexes would you NOT add? Why?
_______________________________________________
_______________________________________________
""")


# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Index Analysis & Optimization")
    print("=" * 60)
    
    test_index_usage()
    practice_exercise()
    
    print("\n" + "=" * 60)
    print("🎓 Key Takeaways:")
    print("=" * 60)
    print("   • Measure query performance to find missing indexes")
    print("   • Remove redundant indexes (left-prefix rule)")
    print("   • Composite indexes can replace single-column indexes")
    print("   • Always justify each index!")

