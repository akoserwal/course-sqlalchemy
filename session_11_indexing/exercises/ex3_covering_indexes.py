"""
Exercise 3: Covering Indexes (Index-Only Scans)

Task: Learn how covering indexes eliminate table lookups
for dramatic performance gains.

Time: 25 minutes
"""

from sqlalchemy import create_engine, Column, Integer, String, Numeric, Index
from sqlalchemy.orm import declarative_base, Session
import time

Base = declarative_base()


# ============================================================================
# Models
# ============================================================================

class ProductRegular(Base):
    """Regular index - requires table lookup"""
    __tablename__ = 'products_regular'
    
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer)
    name = Column(String(200))
    price = Column(Numeric(10, 2))
    description = Column(String(1000))  # Large field
    
    __table_args__ = (
        Index('idx_category', 'category_id'),  # Only category
    )


class ProductCovering(Base):
    """Covering index - includes all queried columns"""
    __tablename__ = 'products_covering'
    
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer)
    name = Column(String(200))
    price = Column(Numeric(10, 2))
    description = Column(String(1000))
    
    __table_args__ = (
        # Includes ALL columns needed by query!
        Index('idx_cover', 'category_id', 'name', 'price'),
    )


# ============================================================================
# Setup & Tests
# ============================================================================

def create_data(engine, model):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        products = [
            model(
                category_id=(i % 10) + 1,
                name=f'Product {i}',
                price=10.0 + i,
                description=f'Description {i}' * 20  # Make table rows large
            )
            for i in range(100000)
        ]
        session.bulk_save_objects(products)
        session.commit()


def test_query(session, model, label):
    """
    Query: Get name and price for products in category
    SELECT name, price FROM products WHERE category_id = 5 LIMIT 100
    """
    print(f"\n🔍 Testing: {label}")
    
    start = time.time()
    for _ in range(100):
        products = session.query(
            model.name,
            model.price
        ).filter(
            model.category_id == 5
        ).limit(100).all()
    elapsed = time.time() - start
    
    print(f"   Time: {elapsed:.3f}s")
    print(f"   Per query: {elapsed/100*1000:.2f}ms")
    
    return elapsed


def run_comparison():
    print("=" * 60)
    print("Covering Index Demonstration")
    print("=" * 60)
    
    print("\n📦 Creating test data...")
    
    # Regular index
    engine_reg = create_engine('sqlite:///regular.db', echo=False)
    create_data(engine_reg, ProductRegular)
    
    # Covering index
    engine_cov = create_engine('sqlite:///covering.db', echo=False)
    create_data(engine_cov, ProductCovering)
    
    # Test
    with Session(engine_reg) as session:
        regular_time = test_query(session, ProductRegular, "Regular Index")
    
    with Session(engine_cov) as session:
        covering_time = test_query(session, ProductCovering, "Covering Index")
    
    # Results
    print("\n" + "=" * 60)
    print("📈 RESULTS")
    print("=" * 60)
    print(f"\nRegular index:  {regular_time:.3f}s")
    print(f"Covering index: {covering_time:.3f}s")
    
    if regular_time > covering_time:
        speedup = regular_time / covering_time
        print(f"\n✅ Covering index is {speedup:.1f}x FASTER!")
    
    print("\n💡 Why?")
    print("   Regular: Index → Find rows → Read table for name/price")
    print("   Covering: Index has everything! No table access needed!")


"""
QUESTIONS:

1. What is a covering index?
   ANSWER:

2. Why is it faster?
   ANSWER:

3. When should you use covering indexes?
   ANSWER:

4. What's the downside?
   ANSWER:
"""


if __name__ == "__main__":
    run_comparison()

