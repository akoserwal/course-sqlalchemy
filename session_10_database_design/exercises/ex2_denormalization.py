"""
Exercise 2: Strategic Denormalization for Performance

Task: Take a normalized schema and strategically denormalize it
to improve read performance while maintaining data integrity.

Time: 20 minutes
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Numeric, DateTime, 
    ForeignKey, Index, func, event
)
from sqlalchemy.orm import declarative_base, Session, relationship
from datetime import datetime
import time

Base = declarative_base()


# ============================================================================
# NORMALIZED SCHEMA (Starting Point)
# ============================================================================

class Category(Base):
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    products = relationship('ProductNormalized', back_populates='category')


class Brand(Base):
    __tablename__ = 'brands'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    products = relationship('ProductNormalized', back_populates='brand')


class ProductNormalized(Base):
    """Fully normalized - requires joins to get category/brand names"""
    __tablename__ = 'products_normalized'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200))
    category_id = Column(Integer, ForeignKey('categories.id'))
    brand_id = Column(Integer, ForeignKey('brands.id'))
    price = Column(Numeric(10, 2))
    
    category = relationship('Category', back_populates='products')
    brand = relationship('Brand', back_populates='products')


# ============================================================================
# YOUR TURN: Create Denormalized Version
# ============================================================================

class ProductDenormalized(Base):
    """
    Denormalized version for better read performance.
    
    YOUR TASK: Add denormalized fields!
    
    HINTS:
    - Keep category_id and brand_id (foreign keys)
    - Add category_name (denormalized from Category)
    - Add brand_name (denormalized from Brand)
    - Add indexes for common queries
    - Add calculated/aggregate fields
    
    THINK ABOUT:
    - Which fields should be denormalized?
    - What are the most common queries?
    - How will you keep denormalized data in sync?
    """
    __tablename__ = 'products_denormalized'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), index=True)
    
    # Foreign keys (keep these!)
    category_id = Column(Integer, index=True)
    brand_id = Column(Integer, index=True)
    
    # TODO: Add denormalized fields here
    # category_name = Column(String(100))  # Denormalized!
    # brand_name = Column(String(100))     # Denormalized!
    
    price = Column(Numeric(10, 2), index=True)
    
    # TODO: Add aggregate fields (updated periodically)
    # times_ordered = Column(Integer, default=0)
    # total_revenue = Column(Numeric(15, 2), default=0)
    # avg_rating = Column(Numeric(3, 2))
    
    # TODO: Add composite indexes for common queries
    __table_args__ = (
        # Index('idx_category_price', 'category_id', 'price'),
        # Index('idx_brand_price', 'brand_id', 'price'),
    )


# ============================================================================
# YOUR TURN: Implement Data Synchronization
# ============================================================================

def sync_denormalized_data(session, product_id, category_name, brand_name):
    """
    Keep denormalized data in sync.
    
    YOUR TASK: Implement this function to update denormalized fields
    when category or brand names change.
    
    HINTS:
    - Update all products with matching category_id or brand_id
    - This is the price you pay for denormalization!
    - Could be called by trigger or application code
    """
    # TODO: Implement synchronization
    pass


# ============================================================================
# Testing Functions
# ============================================================================

def setup_test_data(session, model_class):
    """Create test data"""
    # Create categories
    electronics = Category(id=1, name='Electronics')
    computers = Category(id=2, name='Computers')
    session.add_all([electronics, computers])
    
    # Create brands
    techcorp = Brand(id=1, name='TechCorp')
    megabrand = Brand(id=2, name='MegaBrand')
    session.add_all([techcorp, megabrand])
    
    session.commit()
    
    # Create 10,000 products
    products = []
    for i in range(10000):
        if model_class == ProductNormalized:
            product = ProductNormalized(
                name=f'Product {i}',
                category_id=(i % 2) + 1,
                brand_id=(i % 2) + 1,
                price=99.99 + i
            )
        else:
            # TODO: Create denormalized products with category_name and brand_name
            product = model_class(
                name=f'Product {i}',
                category_id=(i % 2) + 1,
                brand_id=(i % 2) + 1,
                price=99.99 + i
            )
        products.append(product)
    
    session.bulk_save_objects(products)
    session.commit()


def test_normalized_query_performance(session):
    """
    Test query performance with normalized schema.
    Requires 2 JOINS to get category and brand names.
    """
    start = time.time()
    
    # Common query: Get products with category and brand names
    for _ in range(100):  # Run 100 times
        products = session.query(
            ProductNormalized.name,
            ProductNormalized.price,
            Category.name.label('category_name'),
            Brand.name.label('brand_name')
        ).join(
            Category, ProductNormalized.category_id == Category.id
        ).join(
            Brand, ProductNormalized.brand_id == Brand.id
        ).filter(
            ProductNormalized.category_id == 1,
            ProductNormalized.price < 200
        ).limit(20).all()
    
    elapsed = time.time() - start
    return elapsed


def test_denormalized_query_performance(session):
    """
    Test query performance with denormalized schema.
    NO JOINS needed!
    """
    start = time.time()
    
    # Same query but no joins needed!
    for _ in range(100):  # Run 100 times
        # TODO: Implement query using denormalized fields
        # Should be much faster - no joins!
        products = session.query(ProductDenormalized).filter(
            ProductDenormalized.category_id == 1,
            ProductDenormalized.price < 200
        ).limit(20).all()
    
    elapsed = time.time() - start
    return elapsed


# ============================================================================
# Run Tests
# ============================================================================

def run_comparison():
    """Compare normalized vs denormalized performance"""
    
    # Test normalized
    print("\n📊 Testing NORMALIZED schema...")
    engine_norm = create_engine('sqlite:///normalized.db', echo=False)
    Base.metadata.drop_all(engine_norm)
    Base.metadata.create_all(engine_norm)
    
    with Session(engine_norm) as session:
        setup_test_data(session, ProductNormalized)
        norm_time = test_normalized_query_performance(session)
    
    print(f"   Normalized query time: {norm_time:.3f} seconds")
    print(f"   (Requires 2 JOINS)")
    
    # Test denormalized
    print("\n📊 Testing DENORMALIZED schema...")
    engine_denorm = create_engine('sqlite:///denormalized.db', echo=False)
    Base.metadata.drop_all(engine_denorm)
    Base.metadata.create_all(engine_denorm)
    
    with Session(engine_denorm) as session:
        setup_test_data(session, ProductDenormalized)
        denorm_time = test_denormalized_query_performance(session)
    
    print(f"   Denormalized query time: {denorm_time:.3f} seconds")
    print(f"   (NO JOINS)")
    
    # Compare
    print("\n📈 Results:")
    if denorm_time < norm_time:
        speedup = norm_time / denorm_time
        print(f"   ✅ Denormalized is {speedup:.1f}x FASTER!")
    else:
        print(f"   ⚠️  Need to complete denormalized implementation")
    
    print(f"\n💡 Trade-off:")
    print(f"   ✅ Faster reads")
    print(f"   ⚠️  Must sync data when category/brand names change")


# ============================================================================
# Questions to Answer
# ============================================================================

"""
QUESTIONS:

1. What fields did you denormalize? Why those fields?
   ANSWER:

2. When should you update the denormalized fields?
   ANSWER:

3. What happens if category name changes?
   ANSWER:

4. How much faster is denormalized? Why?
   ANSWER:

5. When should you NOT denormalize?
   ANSWER:

6. What are the maintenance costs of denormalization?
   ANSWER:

"""


# ============================================================================
# Bonus Challenge
# ============================================================================

"""
BONUS CHALLENGE:

Implement automatic synchronization using SQLAlchemy events:

@event.listens_for(Category.name, 'set')
def update_products_on_category_change(target, value, oldvalue, initiator):
    '''When category name changes, update all products'''
    # TODO: Update all products with this category_id
    pass

This ensures denormalized data stays in sync automatically!
"""


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 2: Strategic Denormalization")
    print("=" * 60)
    
    run_comparison()
    
    print("\n" + "=" * 60)
    print("✅ Complete the TODO items to see performance gains!")
    print("=" * 60)

