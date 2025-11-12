"""
Exercise 3: Optimize for Read-Heavy Workloads

Task: Design and optimize a product catalog for a read-heavy e-commerce site.
Traffic: 95% reads, 5% writes. Focus on query performance!

Time: 30 minutes
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Numeric, Text, Boolean,
    DateTime, ForeignKey, Index, func, select
)
from sqlalchemy.orm import declarative_base, Session, relationship
from sqlalchemy.dialects.postgresql import TSVECTOR
from datetime import datetime
import time

Base = declarative_base()


# ============================================================================
# BASIC SCHEMA (Unoptimized)
# ============================================================================

class ProductBasic(Base):
    """Basic product table - NO optimization"""
    __tablename__ = 'products_basic'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200))
    description = Column(Text)
    price = Column(Numeric(10, 2))
    category_id = Column(Integer)
    brand_id = Column(Integer)
    stock_quantity = Column(Integer)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# ============================================================================
# YOUR TURN: Create Optimized Version for READ Performance
# ============================================================================

class ProductOptimized(Base):
    """
    Optimized for READ-HEAVY workload.
    
    YOUR TASK: Add optimizations for common read queries!
    
    COMMON QUERIES (optimize for these):
    1. Search products by name
    2. Filter by category and price range
    3. Filter by brand
    4. Sort by price, popularity, rating
    5. Full-text search on name + description
    6. Get top-rated products
    7. Get best-selling products
    
    OPTIMIZATION STRATEGIES:
    - Add indexes on frequently queried fields
    - Add composite indexes for common filter combinations
    - Denormalize category_name and brand_name
    - Add calculated fields (times_ordered, total_revenue)
    - Add covering indexes
    - Consider full-text search indexes
    """
    __tablename__ = 'products_optimized'
    
    # Primary fields
    id = Column(Integer, primary_key=True)
    name = Column(String(200))  # TODO: Add index?
    description = Column(Text)
    price = Column(Numeric(10, 2))  # TODO: Add index?
    
    # Foreign keys
    category_id = Column(Integer)  # TODO: Add index?
    brand_id = Column(Integer)     # TODO: Add index?
    
    # TODO: Denormalize for faster reads
    # category_name = Column(String(100))
    # brand_name = Column(String(100))
    
    stock_quantity = Column(Integer)
    is_active = Column(Boolean, default=True)  # TODO: Add index?
    created_at = Column(DateTime, default=datetime.utcnow)  # TODO: Add index?
    
    # TODO: Add aggregate/calculated fields (updated nightly)
    # times_ordered = Column(Integer, default=0)
    # total_revenue = Column(Numeric(15, 2), default=0)
    # avg_rating = Column(Numeric(3, 2), default=0)
    # review_count = Column(Integer, default=0)
    
    # TODO: Add full-text search
    # search_vector = Column(TSVECTOR)  # PostgreSQL only
    
    # TODO: Add indexes!
    __table_args__ = (
        # Single-column indexes
        # Index('idx_name', 'name'),
        # Index('idx_price', 'price'),
        # Index('idx_category', 'category_id'),
        # Index('idx_brand', 'brand_id'),
        # Index('idx_active', 'is_active'),
        
        # Composite indexes for common queries
        # Index('idx_category_price', 'category_id', 'price'),
        # Index('idx_brand_price', 'brand_id', 'price'),
        # Index('idx_active_category', 'is_active', 'category_id'),
        
        # Covering index (includes all columns needed by query)
        # Index('idx_cover_list', 'category_id', 'name', 'price'),
        
        # Popularity index
        # Index('idx_popularity', 'times_ordered', 'avg_rating'),
        
        # Full-text search index (PostgreSQL)
        # Index('idx_search', 'search_vector', postgresql_using='gin'),
    )


# ============================================================================
# Test Queries (Common E-commerce Queries)
# ============================================================================

def query1_search_by_name(session, model_class):
    """Query 1: Search products by name"""
    return session.query(model_class).filter(
        model_class.name.like('%Laptop%')
    ).all()


def query2_filter_category_price(session, model_class):
    """Query 2: Filter by category and price range (VERY COMMON)"""
    return session.query(model_class).filter(
        model_class.category_id == 1,
        model_class.price.between(100, 500)
    ).all()


def query3_filter_brand(session, model_class):
    """Query 3: Filter by brand"""
    return session.query(model_class).filter(
        model_class.brand_id == 5
    ).all()


def query4_sort_by_price(session, model_class):
    """Query 4: Get products sorted by price"""
    return session.query(model_class).order_by(
        model_class.price.asc()
    ).limit(20).all()


def query5_active_products_by_category(session, model_class):
    """Query 5: Get active products in category"""
    return session.query(model_class).filter(
        model_class.is_active == True,
        model_class.category_id == 2
    ).all()


def query6_list_with_details(session, model_class):
    """
    Query 6: Product listing (needs name, price, category_name)
    
    With optimization: Single table lookup (denormalized)
    Without optimization: Needs JOIN to get category_name
    """
    # TODO: Implement optimized version using denormalized fields
    return session.query(
        model_class.name,
        model_class.price,
        # model_class.category_name  # Denormalized!
    ).filter(
        model_class.category_id == 1
    ).limit(50).all()


# ============================================================================
# Performance Testing
# ============================================================================

def setup_test_data(engine, model_class):
    """Create test data"""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        products = []
        for i in range(50000):  # 50,000 products
            product = model_class(
                name=f'Product {i} Laptop Computer',
                description=f'Description for product {i}',
                price=99.99 + (i % 1000),
                category_id=(i % 10) + 1,
                brand_id=(i % 20) + 1,
                stock_quantity=i % 100,
                is_active=(i % 10) != 0,  # 90% active
            )
            
            # Add denormalized fields if they exist
            if hasattr(model_class, 'category_name'):
                product.category_name = f'Category {product.category_id}'
            if hasattr(model_class, 'brand_name'):
                product.brand_name = f'Brand {product.brand_id}'
            if hasattr(model_class, 'times_ordered'):
                product.times_ordered = i % 500
            if hasattr(model_class, 'avg_rating'):
                product.avg_rating = 3.0 + (i % 20) / 10.0
            
            products.append(product)
        
        session.bulk_save_objects(products)
        session.commit()
        print(f"   Created 50,000 products")


def run_performance_test(engine, model_class, label):
    """Run all queries and measure performance"""
    with Session(engine) as session:
        queries = [
            ('Search by name', query1_search_by_name),
            ('Filter category + price', query2_filter_category_price),
            ('Filter by brand', query3_filter_brand),
            ('Sort by price', query4_sort_by_price),
            ('Active products', query5_active_products_by_category),
            ('List with details', query6_list_with_details),
        ]
        
        total_time = 0
        print(f"\n{label}:")
        print("-" * 60)
        
        for query_name, query_func in queries:
            start = time.time()
            
            # Run query 10 times
            for _ in range(10):
                results = query_func(session, model_class)
            
            elapsed = time.time() - start
            total_time += elapsed
            
            print(f"   {query_name:30} {elapsed:.3f}s")
        
        print(f"   {'TOTAL':30} {total_time:.3f}s")
        
        return total_time


def run_comparison():
    """Compare basic vs optimized performance"""
    
    print("=" * 60)
    print("Read Optimization Comparison")
    print("=" * 60)
    
    # Test basic (unoptimized)
    print("\n📊 Setting up BASIC (unoptimized) schema...")
    engine_basic = create_engine('sqlite:///read_basic.db', echo=False)
    setup_test_data(engine_basic, ProductBasic)
    basic_time = run_performance_test(engine_basic, ProductBasic, "BASIC (No Optimization)")
    
    # Test optimized
    print("\n📊 Setting up OPTIMIZED schema...")
    engine_opt = create_engine('sqlite:///read_optimized.db', echo=False)
    setup_test_data(engine_opt, ProductOptimized)
    opt_time = run_performance_test(engine_opt, ProductOptimized, "OPTIMIZED (With Indexes)")
    
    # Results
    print("\n" + "=" * 60)
    print("📈 RESULTS")
    print("=" * 60)
    print(f"Basic (unoptimized):  {basic_time:.3f}s")
    print(f"Optimized:            {opt_time:.3f}s")
    
    if opt_time < basic_time:
        speedup = basic_time / opt_time
        print(f"\n✅ Optimized version is {speedup:.1f}x FASTER!")
    else:
        print(f"\n⚠️  Complete optimization tasks to see improvement")
    
    print("\n💡 Optimization Techniques Applied:")
    print("   ✅ Indexes on frequently queried columns")
    print("   ✅ Composite indexes for common filter combinations")
    print("   ✅ Denormalized fields to avoid joins")
    print("   ✅ Covering indexes for common queries")


# ============================================================================
# Questions to Answer
# ============================================================================

"""
QUESTIONS:

1. Which queries benefit most from indexes? Why?
   ANSWER:

2. What's the difference between single-column and composite indexes?
   ANSWER:

3. What is a "covering index" and when is it useful?
   ANSWER:

4. Why denormalize category_name and brand_name?
   ANSWER:

5. What fields should be indexed?
   RULE OF THUMB:
   - Fields in WHERE clauses
   - Fields in JOIN conditions
   - Fields in ORDER BY
   - Foreign keys
   
6. What's the cost of too many indexes?
   ANSWER:

7. For a read-heavy system (95% reads), what's your strategy?
   ANSWER:

"""


# ============================================================================
# Bonus Challenge
# ============================================================================

"""
BONUS CHALLENGE:

Implement query 7: Full-text search

For PostgreSQL:
1. Add search_vector column with TSVECTOR type
2. Create GIN index on search_vector
3. Update search_vector when name/description changes
4. Query using ts_query

def query7_fulltext_search(session, model_class):
    return session.query(model_class).filter(
        model_class.search_vector.match('laptop computer')
    ).all()

This is 10-100x faster than LIKE queries!
"""


if __name__ == "__main__":
    run_comparison()
    
    print("\n" + "=" * 60)
    print("✅ Complete optimization tasks in ProductOptimized!")
    print("=" * 60)

