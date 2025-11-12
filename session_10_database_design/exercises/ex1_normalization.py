"""
Exercise 1: Normalize an E-commerce Schema

Task: Take the denormalized schema below and normalize it to 3NF.
Then compare performance between normalized and denormalized versions.

Time: 20 minutes
"""

from sqlalchemy import create_engine, Column, Integer, String, Numeric, DateTime, Text
from sqlalchemy.orm import declarative_base, Session
from datetime import datetime
import time

Base = declarative_base()


# ============================================================================
# DENORMALIZED (BAD) - Violates Normal Forms
# ============================================================================

class OrderDenormalized(Base):
    """
    This table violates multiple normal forms:
    - Customer data repeated for every order
    - Can't easily update customer info
    - Insertion/update/deletion anomalies
    
    YOUR TASK: Create normalized version below!
    """
    __tablename__ = 'orders_denormalized'
    
    order_id = Column(Integer, primary_key=True)
    order_date = Column(DateTime, default=datetime.utcnow)
    
    # Customer data (REDUNDANT! Violates 3NF)
    customer_name = Column(String(100))
    customer_email = Column(String(100))
    customer_phone = Column(String(20))
    customer_address = Column(Text)
    customer_city = Column(String(100))
    customer_state = Column(String(50))
    customer_zip = Column(String(10))
    
    # Product data (REDUNDANT! Violates 2NF/3NF)
    product_name = Column(String(200))
    product_description = Column(Text)
    product_category = Column(String(100))
    product_brand = Column(String(100))
    
    # Order details
    quantity = Column(Integer)
    price = Column(Numeric(10, 2))
    total = Column(Numeric(10, 2))


# ============================================================================
# YOUR TURN: Create Normalized Version (3NF)
# ============================================================================

# TODO: Create Customer table
class Customer(Base):
    """
    Extract customer data into separate table.
    
    HINTS:
    - customer_id should be primary key
    - Include: name, email, phone, address, city, state, zip
    - Add indexes on email (often searched)
    """
    __tablename__ = 'customers'
    
    # TODO: Add columns here
    pass


# TODO: Create Product table
class Product(Base):
    """
    Extract product data into separate table.
    
    HINTS:
    - product_id should be primary key
    - Include: name, description, category, brand, price
    - Add indexes on name and category (often searched)
    """
    __tablename__ = 'products'
    
    # TODO: Add columns here
    pass


# TODO: Create Category table (further normalization)
class Category(Base):
    """
    Extract category into its own table.
    
    HINTS:
    - category_id should be primary key
    - Include: name, description
    - Products will reference this
    """
    __tablename__ = 'categories'
    
    # TODO: Add columns here
    pass


# TODO: Create Brand table (further normalization)
class Brand(Base):
    """
    Extract brand into its own table.
    
    HINTS:
    - brand_id should be primary key
    - Include: name, description, website
    - Products will reference this
    """
    __tablename__ = 'brands'
    
    # TODO: Add columns here
    pass


# TODO: Create Order table (normalized)
class Order(Base):
    """
    Normalized order table.
    
    HINTS:
    - order_id should be primary key
    - customer_id should be foreign key
    - Include: order_date, total_amount
    - NO product information (that's in order_items)
    """
    __tablename__ = 'orders'
    
    # TODO: Add columns here
    pass


# TODO: Create OrderItem table (junction table)
class OrderItem(Base):
    """
    Junction table for Order-Product many-to-many relationship.
    
    HINTS:
    - order_item_id should be primary key
    - order_id should be foreign key
    - product_id should be foreign key
    - Include: quantity, price_at_purchase (historical!)
    - Why price_at_purchase? Product price might change!
    """
    __tablename__ = 'order_items'
    
    # TODO: Add columns here
    pass


# ============================================================================
# Testing Functions
# ============================================================================

def test_denormalized_performance():
    """Test insert performance with denormalized schema"""
    engine = create_engine('sqlite:///denormalized.db', echo=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        start = time.time()
        
        # Insert 1000 orders for same customer
        for i in range(1000):
            order = OrderDenormalized(
                # Customer data repeated 1000 times! (Inefficient)
                customer_name='John Doe',
                customer_email='john@example.com',
                customer_phone='555-0100',
                customer_address='123 Main St',
                customer_city='New York',
                customer_state='NY',
                customer_zip='10001',
                # Product data
                product_name='Laptop',
                product_description='15 inch laptop',
                product_category='Electronics',
                product_brand='TechCorp',
                quantity=1,
                price=999.99,
                total=999.99
            )
            session.add(order)
        
        session.commit()
        elapsed = time.time() - start
        
        print(f"Denormalized: {elapsed:.3f} seconds")
        print(f"Database size: {get_db_size('denormalized.db')} bytes")


def test_normalized_performance():
    """Test insert performance with normalized schema"""
    # TODO: Implement this after creating normalized tables
    print("\nNormalized: TODO - Implement after creating tables!")
    print("Expected: Faster inserts, smaller database")


def get_db_size(filename):
    """Get database file size"""
    import os
    return os.path.getsize(filename)


# ============================================================================
# Questions to Answer
# ============================================================================

"""
QUESTIONS:

1. What normal form does OrderDenormalized violate?
   ANSWER: 

2. What are the problems with OrderDenormalized?
   ANSWER:
   - 
   - 
   - 

3. In your normalized design, which tables have foreign keys?
   ANSWER:

4. Why do we store price_at_purchase in OrderItem instead of just using Product.price?
   ANSWER:

5. What are the trade-offs of normalization?
   PROS:
   - 
   CONS:
   - 

6. When might you actually WANT the denormalized design?
   ANSWER:

"""


# ============================================================================
# Bonus Challenge
# ============================================================================

"""
BONUS CHALLENGE:

Add a query comparison:

1. Denormalized query: Get all orders for a customer
   - Just filter OrderDenormalized by customer_email
   
2. Normalized query: Get all orders for a customer
   - Join Order with Customer
   - Join Order with OrderItem
   - Join OrderItem with Product
   
Which is faster? Why?

Hint: Normalized has more joins but better organized data!
"""


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 1: Database Normalization")
    print("=" * 60)
    
    print("\n📊 Testing denormalized schema...")
    test_denormalized_performance()
    
    print("\n📊 Testing normalized schema...")
    test_normalized_performance()
    
    print("\n" + "=" * 60)
    print("✅ Complete the TODO items above!")
    print("=" * 60)

