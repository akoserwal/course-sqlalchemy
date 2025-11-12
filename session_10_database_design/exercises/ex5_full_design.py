"""
Exercise 5: Complete E-commerce Database Design

Task: Design a complete e-commerce database from scratch, applying
all the principles learned. Make informed design decisions based on
workload requirements.

Time: 45 minutes
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Numeric, Text, Boolean,
    DateTime, ForeignKey, Index, CheckConstraint, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, Session, relationship
from datetime import datetime

Base = declarative_base()


# ============================================================================
# REQUIREMENTS
# ============================================================================

"""
BUSINESS REQUIREMENTS:

1. Product Catalog
   - 100,000 products
   - 50 categories (hierarchical - categories can have subcategories)
   - 200 brands
   - Products have: name, description, price, SKU, images
   - Full-text search needed
   - Read-heavy: 95% reads, 5% writes

2. Shopping Cart
   - Users can add/remove items
   - Cart persists between sessions
   - Write-heavy: users constantly modify carts

3. Orders
   - 1 million orders per year
   - Order history queries are common
   - Need to track: status, payment, shipping
   - Write-heavy during creation, read-heavy after
   - Historical data must be preserved

4. Customers
   - 500,000 customers
   - Multiple addresses per customer
   - Order history (read-heavy)
   - Profile updates (rare)

5. Reviews & Ratings
   - Products can have reviews
   - Average rating displayed on product pages
   - Write-moderate, read-heavy

6. Inventory
   - Track stock levels
   - Reserve stock during checkout
   - High concurrency (race conditions possible!)
   - Write-heavy

7. Performance Requirements
   - Product listing: < 100ms
   - Search: < 200ms
   - Checkout: < 500ms
   - Order history: < 300ms
"""


# ============================================================================
# YOUR DESIGN: Customer & Auth
# ============================================================================

class Customer(Base):
    """
    Customer/User table
    
    DESIGN DECISIONS:
    - What should be indexed?
    - What about email uniqueness?
    - Password hashing?
    - Customer name denormalized in orders?
    """
    __tablename__ = 'customers'
    
    # TODO: Design customer table
    # Consider:
    # - Primary key
    # - Username/email (unique, indexed)
    # - Password hash
    # - Profile fields
    # - Account status
    # - Timestamps
    
    id = Column(Integer, primary_key=True)
    # TODO: Add more columns
    
    # TODO: Add relationships
    # addresses = relationship('Address', ...)
    # orders = relationship('Order', ...)
    # cart = relationship('Cart', ...)
    # reviews = relationship('Review', ...)


class Address(Base):
    """
    Customer addresses (billing/shipping)
    
    DESIGN DECISIONS:
    - Normalized (separate table) or denormalized in orders?
    - If normalized: easier updates but more joins
    - If denormalized: faster reads but update issues
    """
    __tablename__ = 'addresses'
    
    # TODO: Design address table
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    # TODO: Add address fields
    # TODO: Add is_default flag?
    # TODO: Add type (BILLING/SHIPPING)?


# ============================================================================
# YOUR DESIGN: Product Catalog
# ============================================================================

class Category(Base):
    """
    Product categories
    
    DESIGN DECISIONS:
    - Hierarchical (self-referential)?
    - Should we denormalize category path?
    - E.g., "Electronics > Computers > Laptops"
    """
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    # TODO: Add parent_id for hierarchy?
    # TODO: Add slug for URLs?
    # TODO: Add denormalized path?


class Brand(Base):
    """Brand table"""
    __tablename__ = 'brands'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    # TODO: Add more fields


class Product(Base):
    """
    Product table - READ HEAVY!
    
    DESIGN DECISIONS:
    - Denormalize category_name and brand_name? YES (avoid joins)
    - Index on what? name, category_id, brand_id, price
    - Composite indexes? category_id + price (common filter)
    - Full-text search? Add search_vector (PostgreSQL)
    - Aggregate fields? times_ordered, avg_rating (updated nightly)
    - Stock tracking? Here or separate table?
    
    OPTIMIZATION STRATEGY:
    Read-heavy → Aggressive denormalization and indexing
    """
    __tablename__ = 'products'
    
    # Primary fields
    id = Column(Integer, primary_key=True)
    sku = Column(String(50), unique=True, index=True)
    name = Column(String(200), index=True)
    description = Column(Text)
    price = Column(Numeric(10, 2), index=True)
    
    # Foreign keys
    category_id = Column(Integer, ForeignKey('categories.id'), index=True)
    brand_id = Column(Integer, ForeignKey('brands.id'), index=True)
    
    # TODO: Denormalize for read performance?
    # category_name = Column(String(100))
    # brand_name = Column(String(100))
    
    # Stock
    stock_quantity = Column(Integer, default=0)
    
    # Status
    is_active = Column(Boolean, default=True, index=True)
    
    # TODO: Aggregate fields (updated periodically)
    # times_ordered = Column(Integer, default=0)
    # total_revenue = Column(Numeric(15, 2), default=0)
    # avg_rating = Column(Numeric(3, 2))
    # review_count = Column(Integer, default=0)
    
    # TODO: Add full-text search?
    # search_vector = Column(TSVECTOR)  # PostgreSQL
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # TODO: Add indexes!
    __table_args__ = (
        # CheckConstraint('price > 0', name='positive_price'),
        # CheckConstraint('stock_quantity >= 0', name='non_negative_stock'),
        # Index('idx_category_price', 'category_id', 'price'),
        # Index('idx_brand_price', 'brand_id', 'price'),
        # Index('idx_search', 'search_vector', postgresql_using='gin'),
    )


# ============================================================================
# YOUR DESIGN: Shopping Cart
# ============================================================================

class Cart(Base):
    """
    Shopping cart - WRITE HEAVY!
    
    DESIGN DECISIONS:
    - One cart per user? Yes (unique constraint)
    - Denormalize cart total? Yes (avoid recalculating)
    - Minimal indexes (write-heavy)
    """
    __tablename__ = 'carts'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'), unique=True)
    # TODO: Denormalize total?
    # total = Column(Numeric(10, 2), default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CartItem(Base):
    """
    Cart items - WRITE HEAVY!
    
    DESIGN DECISIONS:
    - Minimal indexes (only FK)
    - Denormalize product name/price? Debatable
      - Pro: Faster display
      - Con: More write overhead
    """
    __tablename__ = 'cart_items'
    
    id = Column(Integer, primary_key=True)
    cart_id = Column(Integer, ForeignKey('carts.id'), index=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    quantity = Column(Integer, default=1)
    
    # TODO: Denormalize for read performance?
    # product_name = Column(String(200))
    # product_price = Column(Numeric(10, 2))
    
    __table_args__ = (
        # UniqueConstraint('cart_id', 'product_id', name='unique_cart_product'),
        # CheckConstraint('quantity > 0', name='positive_quantity'),
    )


# ============================================================================
# YOUR DESIGN: Orders
# ============================================================================

class Order(Base):
    """
    Orders - MIXED workload
    
    DESIGN DECISIONS:
    - Denormalize customer name/email? YES (orders are historical)
    - Denormalize totals? YES (calculated once)
    - Partition by date? YES (millions of rows)
    - Index on customer_id + order_date? YES (order history query)
    - Index on status? YES (processing queries)
    
    WRITE STRATEGY:
    - Initial write: Heavy (atomic order creation)
    - After creation: Read-heavy
    
    OPTIMIZATION:
    - Partition by month
    - Minimal indexes initially
    - Can add more indexes to old partitions
    """
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'), index=True)
    
    # TODO: Denormalize customer data? (YES - historical record)
    # customer_name = Column(String(100))
    # customer_email = Column(String(100))
    
    # Order details
    order_date = Column(DateTime, default=datetime.utcnow, index=True)
    status = Column(String(20), index=True)  # PENDING, PROCESSING, SHIPPED, DELIVERED
    
    # TODO: Denormalize calculated totals? (YES)
    # subtotal = Column(Numeric(10, 2))
    # tax_amount = Column(Numeric(10, 2))
    # shipping_amount = Column(Numeric(10, 2))
    # total_amount = Column(Numeric(10, 2), index=True)
    
    # TODO: Add composite indexes for common queries
    __table_args__ = (
        # Index('idx_customer_date', 'customer_id', 'order_date'),
        # Index('idx_status_date', 'status', 'order_date'),
    )


class OrderItem(Base):
    """
    Order items - WRITE HEAVY during creation
    
    DESIGN DECISIONS:
    - Store historical price! Product price might change
    - Denormalize product name? YES (order is historical)
    - Minimal indexes (write-heavy)
    """
    __tablename__ = 'order_items'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), index=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    
    # Historical data (IMPORTANT!)
    product_name = Column(String(200))  # Product name at time of purchase
    price_at_purchase = Column(Numeric(10, 2))  # Price at time of purchase
    quantity = Column(Integer)
    
    # TODO: Add constraints
    __table_args__ = (
        # CheckConstraint('quantity > 0', name='positive_quantity'),
        # CheckConstraint('price_at_purchase > 0', name='positive_price'),
    )


# ============================================================================
# YOUR DESIGN: Reviews & Ratings
# ============================================================================

class Review(Base):
    """
    Product reviews - MODERATE writes, HEAVY reads
    
    DESIGN DECISIONS:
    - Index on product_id? YES (showing reviews)
    - Denormalize customer_name? YES (historical)
    - Store rating separately? No, part of review
    - Update product.avg_rating? YES (denormalized aggregate)
    """
    __tablename__ = 'reviews'
    
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'), index=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    
    # TODO: Denormalize customer name?
    # customer_name = Column(String(100))
    
    rating = Column(Integer)  # 1-5
    title = Column(String(200))
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # TODO: Add constraints
    __table_args__ = (
        # CheckConstraint('rating >= 1 AND rating <= 5', name='valid_rating'),
        # UniqueConstraint('product_id', 'customer_id', name='one_review_per_customer'),
        # Index('idx_product_created', 'product_id', 'created_at'),
    )


# ============================================================================
# Design Documentation
# ============================================================================

"""
DESIGN SUMMARY:

Complete the tables above, then document your decisions:

1. NORMALIZATION DECISIONS:
   Where did you normalize?
   - 
   
   Where did you denormalize?
   - 
   
   Why?
   - 

2. INDEXING STRATEGY:
   Read-heavy tables (aggressive indexing):
   - 
   
   Write-heavy tables (minimal indexing):
   - 
   
   Composite indexes:
   - 

3. DATA INTEGRITY:
   Constraints added:
   - 
   
   Foreign keys:
   - 
   
   Unique constraints:
   - 

4. PERFORMANCE OPTIMIZATIONS:
   For reads:
   - 
   
   For writes:
   - 
   
   For searches:
   - 

5. SCALABILITY CONSIDERATIONS:
   Partitioning:
   - 
   
   Archiving strategy:
   - 
   
   Read replicas:
   - 

6. TRADE-OFFS MADE:
   What did you sacrifice for performance?
   - 
   
   What maintenance is required?
   - 
   
   What are the risks?
   - 
"""


# ============================================================================
# Testing Your Design
# ============================================================================

def test_common_queries():
    """
    Test common queries to validate design
    
    YOUR TASK: Implement and time these queries
    """
    engine = create_engine('sqlite:///ecommerce.db', echo=True)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # TODO: Test these queries
        
        # 1. Product listing with category and brand names (NO JOINS if denormalized)
        # products = session.query(Product).filter(...).all()
        
        # 2. Product search by name
        # products = session.query(Product).filter(Product.name.like('%laptop%')).all()
        
        # 3. Filter by category and price range
        # products = session.query(Product).filter(
        #     Product.category_id == 1,
        #     Product.price.between(100, 500)
        # ).all()
        
        # 4. Customer order history
        # orders = session.query(Order).filter(
        #     Order.customer_id == 123
        # ).order_by(Order.order_date.desc()).all()
        
        # 5. Get order with items (denormalized product names)
        # order = session.query(Order).filter(Order.id == 1).first()
        # items = order.items  # No join to products needed!
        
        pass


def test_write_performance():
    """Test order creation performance"""
    # TODO: Test atomic order creation
    # Should be fast even with denormalized data
    pass


# ============================================================================
# Bonus: Create Sample Data
# ============================================================================

def create_sample_data():
    """
    Create realistic sample data to test your design
    
    YOUR TASK: Implement data generation
    """
    # TODO: Create:
    # - 1000 products
    # - 100 customers
    # - 500 orders
    # - 200 reviews
    pass


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 5: Complete E-commerce Database Design")
    print("=" * 60)
    
    print("\n📋 Requirements:")
    print("   - Design all tables")
    print("   - Make normalization/denormalization decisions")
    print("   - Add appropriate indexes")
    print("   - Add constraints")
    print("   - Document your decisions")
    
    print("\n✅ TODO:")
    print("   1. Complete all table definitions")
    print("   2. Add relationships")
    print("   3. Add indexes")
    print("   4. Add constraints")
    print("   5. Document design decisions")
    print("   6. Test with sample queries")
    
    print("\n🎯 Goal:")
    print("   A production-ready e-commerce database design!")
    print("=" * 60)

