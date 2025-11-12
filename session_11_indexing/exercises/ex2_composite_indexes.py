"""
Exercise 2: Composite Indexes & Column Order

Task: Learn how composite indexes work and why column order matters.
Master the left-prefix rule!

Time: 25 minutes
"""

from sqlalchemy import create_engine, Column, Integer, String, Numeric, Index
from sqlalchemy.orm import declarative_base, Session
import time

Base = declarative_base()


# ============================================================================
# Models
# ============================================================================

class ProductNoIndex(Base):
    """No indexes"""
    __tablename__ = 'products_no_index'
    
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer)
    brand_id = Column(Integer)
    price = Column(Numeric(10, 2))
    name = Column(String(200))


class ProductSingleIndex(Base):
    """Single-column indexes"""
    __tablename__ = 'products_single'
    
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer, index=True)
    brand_id = Column(Integer, index=True)
    price = Column(Numeric(10, 2), index=True)
    name = Column(String(200))


class ProductCompositeGood(Base):
    """Composite index - GOOD order"""
    __tablename__ = 'products_composite_good'
    
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer)
    brand_id = Column(Integer)
    price = Column(Numeric(10, 2))
    name = Column(String(200))
    
    __table_args__ = (
        # Order: Equality → Range → Sort
        Index('idx_cat_price', 'category_id', 'price'),
    )


class ProductCompositeBad(Base):
    """Composite index - BAD order"""
    __tablename__ = 'products_composite_bad'
    
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer)
    brand_id = Column(Integer)
    price = Column(Numeric(10, 2))
    name = Column(String(200))
    
    __table_args__ = (
        # Wrong order!
        Index('idx_price_cat', 'price', 'category_id'),
    )


# ============================================================================
# Setup Data
# ============================================================================

def create_test_data(engine, model_class):
    """Create 50,000 products"""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        products = []
        for i in range(50000):
            product = model_class(
                category_id=(i % 10) + 1,  # 10 categories
                brand_id=(i % 50) + 1,      # 50 brands
                price=10.0 + (i % 1000),
                name=f'Product {i}'
            )
            products.append(product)
            
            if len(products) >= 5000:
                session.bulk_save_objects(products)
                products = []
        
        if products:
            session.bulk_save_objects(products)
        
        session.commit()


# ============================================================================
# Test Queries
# ============================================================================

def test_query1_category_only(session, model_class, label):
    """
    Query 1: Filter by category only
    WHERE category_id = 5
    """
    print(f"\nQuery 1 (category only): {label}")
    
    start = time.time()
    for _ in range(100):
        products = session.query(model_class).filter(
            model_class.category_id == 5
        ).all()
    elapsed = time.time() - start
    
    print(f"   Time: {elapsed:.3f}s")
    return elapsed


def test_query2_category_and_price(session, model_class, label):
    """
    Query 2: Filter by category AND price range (MOST COMMON)
    WHERE category_id = 5 AND price BETWEEN 100 AND 500
    """
    print(f"\nQuery 2 (category + price): {label}")
    
    start = time.time()
    for _ in range(100):
        products = session.query(model_class).filter(
            model_class.category_id == 5,
            model_class.price.between(100, 500)
        ).all()
    elapsed = time.time() - start
    
    print(f"   Time: {elapsed:.3f}s")
    return elapsed


def test_query3_price_only(session, model_class, label):
    """
    Query 3: Filter by price only
    WHERE price BETWEEN 100 AND 500
    """
    print(f"\nQuery 3 (price only): {label}")
    
    start = time.time()
    for _ in range(100):
        products = session.query(model_class).filter(
            model_class.price.between(100, 500)
        ).all()
    elapsed = time.time() - start
    
    print(f"   Time: {elapsed:.3f}s")
    return elapsed


def test_query4_category_order_by_price(session, model_class, label):
    """
    Query 4: Filter by category, ORDER BY price
    WHERE category_id = 5 ORDER BY price
    """
    print(f"\nQuery 4 (category + ORDER BY price): {label}")
    
    start = time.time()
    for _ in range(100):
        products = session.query(model_class).filter(
            model_class.category_id == 5
        ).order_by(model_class.price).limit(20).all()
    elapsed = time.time() - start
    
    print(f"   Time: {elapsed:.3f}s")
    return elapsed


# ============================================================================
# Main Comparison
# ============================================================================

def run_comparison():
    """Compare different indexing strategies"""
    
    print("=" * 60)
    print("Composite Index Comparison")
    print("=" * 60)
    
    engines = {
        'No Index': create_engine('sqlite:///no_index.db', echo=False),
        'Single Indexes': create_engine('sqlite:///single.db', echo=False),
        'Composite (Good)': create_engine('sqlite:///composite_good.db', echo=False),
        'Composite (Bad)': create_engine('sqlite:///composite_bad.db', echo=False),
    }
    
    models = {
        'No Index': ProductNoIndex,
        'Single Indexes': ProductSingleIndex,
        'Composite (Good)': ProductCompositeGood,
        'Composite (Bad)': ProductCompositeBad,
    }
    
    results = {}
    
    for label, engine in engines.items():
        print(f"\n{'='*60}")
        print(f"Testing: {label}")
        print(f"{'='*60}")
        
        model = models[label]
        
        print(f"\n📦 Creating test data...")
        create_test_data(engine, model)
        
        with Session(engine) as session:
            q1 = test_query1_category_only(session, model, label)
            q2 = test_query2_category_and_price(session, model, label)
            q3 = test_query3_price_only(session, model, label)
            q4 = test_query4_category_order_by_price(session, model, label)
            
            results[label] = {
                'q1': q1,
                'q2': q2,
                'q3': q3,
                'q4': q4
            }
    
    # ========================================
    # Results Summary
    # ========================================
    print("\n" + "=" * 60)
    print("📈 RESULTS SUMMARY")
    print("=" * 60)
    
    queries = [
        ('Query 1 (category only)', 'q1'),
        ('Query 2 (category + price)', 'q2'),
        ('Query 3 (price only)', 'q3'),
        ('Query 4 (category + ORDER BY)', 'q4'),
    ]
    
    for query_name, query_key in queries:
        print(f"\n{query_name}:")
        for label in ['No Index', 'Single Indexes', 'Composite (Good)', 'Composite (Bad)']:
            time_val = results[label][query_key]
            print(f"   {label:20s}: {time_val:.3f}s")
    
    # ========================================
    # Analysis
    # ========================================
    print("\n" + "=" * 60)
    print("📊 ANALYSIS")
    print("=" * 60)
    
    print("\n✅ Composite (Good) Index Performance:")
    good = results['Composite (Good)']
    bad = results['Composite (Bad)']
    none = results['No Index']
    
    print(f"\n   Query 1 (category only):")
    print(f"      Can use index! Left prefix rule applies.")
    speedup = none['q1'] / good['q1']
    print(f"      Speedup: {speedup:.1f}x faster")
    
    print(f"\n   Query 2 (category + price):")
    print(f"      Perfect match! Both columns in index.")
    speedup = none['q2'] / good['q2']
    print(f"      Speedup: {speedup:.1f}x faster")
    
    print(f"\n   Query 3 (price only):")
    print(f"      Cannot use index efficiently (skips left column)")
    speedup = good['q3'] / none['q3']
    if speedup > 0.8:
        print(f"      Similar performance to no index")
    
    print(f"\n❌ Composite (Bad) Index Performance:")
    print(f"\n   Query 1 (category only):")
    print(f"      Cannot use index! Category is not leftmost.")
    speedup = bad['q1'] / none['q1']
    if speedup > 0.8:
        print(f"      Similar to no index (table scan)")
    
    print("\n💡 LEFT-PREFIX RULE:")
    print("   Index (A, B, C) can be used for:")
    print("      ✅ WHERE A = X")
    print("      ✅ WHERE A = X AND B = Y")
    print("      ✅ WHERE A = X AND B = Y AND C = Z")
    print("   But NOT for:")
    print("      ❌ WHERE B = Y")
    print("      ❌ WHERE C = Z")
    print("      ❌ WHERE B = Y AND C = Z")


# ============================================================================
# Questions to Answer
# ============================================================================

"""
QUESTIONS:

1. What is the left-prefix rule?
   ANSWER:

2. Why does composite index (category_id, price) work for "category_id only" queries?
   ANSWER:

3. Why doesn't (price, category_id) work for "category_id only" queries?
   ANSWER:

4. What's the optimal column order for composite indexes?
   RULE:
   1. Equality columns first (=, IN)
   2. Range columns second (<, >, BETWEEN)
   3. Sort columns last (ORDER BY)

5. Is Index(A, B) the same as Index(B, A)?
   ANSWER:

6. When should you use composite indexes vs multiple single-column indexes?
   ANSWER:

"""


# ============================================================================
# Bonus Challenge
# ============================================================================

"""
BONUS CHALLENGE:

Create an index for this query:
  WHERE category_id = 1 
  AND brand_id = 5
  AND price BETWEEN 100 AND 500
  ORDER BY name

What's the optimal index column order?

Try:
1. (category_id, brand_id, price, name)
2. (price, category_id, brand_id, name)
3. (name, category_id, brand_id, price)

Which is fastest? Why?
"""


if __name__ == "__main__":
    run_comparison()
    
    print("\n" + "=" * 60)
    print("✅ Exercise Complete!")
    print("=" * 60)
    print("\n🎓 Key Takeaways:")
    print("   • Column order MATTERS in composite indexes!")
    print("   • Left-prefix rule determines usability")
    print("   • Order: Equality → Range → Sort")

