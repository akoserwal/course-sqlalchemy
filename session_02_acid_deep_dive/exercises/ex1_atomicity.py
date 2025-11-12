"""
Exercise 1: Breaking and Fixing Atomicity
Duration: 20 minutes
Difficulty: Medium

OBJECTIVE:
Understand what happens when operations are not atomic and learn how
to implement proper atomic transactions.

SCENARIO:
You're building an e-commerce system. When a customer places an order:
1. Create the order record
2. Deduct inventory for each product
3. Create a payment record

All three steps must succeed together or fail together!
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, text
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.exc import IntegrityError

Base = declarative_base()


class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    stock = Column(Integer, nullable=False, default=0)
    price = Column(Float, nullable=False)


class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    customer_name = Column(String, nullable=False)
    product_id = Column(Integer, nullable=False)
    quantity = Column(Integer, nullable=False)
    total_price = Column(Float, nullable=False)


class Payment(Base):
    __tablename__ = 'payments'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String, default='PENDING')


# Setup database
engine = create_engine('sqlite:///atomicity_demo.db', echo=False)
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)


def setup_initial_data():
    """Add some test products"""
    with Session(engine) as session:
        products = [
            Product(name="Laptop", stock=10, price=999.99),
            Product(name="Mouse", stock=50, price=25.50),
            Product(name="Keyboard", stock=30, price=75.00),
        ]
        session.add_all(products)
        session.commit()
    print("✅ Initial data created")


def place_order_broken(customer_name, product_id, quantity):
    """
    Task 1: This function is BROKEN - it's not atomic!
    
    Run this function and observe what happens when it fails.
    Then identify the problem.
    """
    # TODO: Run this function and see what happens
    # Hint: Try ordering 100 Laptops (more than available stock)
    
    session1 = Session(engine)
    session2 = Session(engine)
    session3 = Session(engine)
    
    try:
        # Step 1: Create order
        product = session1.query(Product).filter_by(id=product_id).first()
        if not product:
            raise ValueError("Product not found")
        
        order = Order(
            customer_name=customer_name,
            product_id=product_id,
            quantity=quantity,
            total_price=product.price * quantity
        )
        session1.add(order)
        session1.commit()  # ⚠️ Committing immediately!
        print(f"✅ Order {order.id} created")
        
        # Step 2: Deduct inventory
        product = session2.query(Product).filter_by(id=product_id).first()
        if product.stock < quantity:
            raise ValueError(f"Insufficient stock! Have {product.stock}, need {quantity}")
        
        product.stock -= quantity
        session2.commit()  # ⚠️ Committing immediately!
        print(f"✅ Inventory updated")
        
        # Step 3: Create payment
        payment = Payment(
            order_id=order.id,
            amount=order.total_price,
            status='COMPLETED'
        )
        session3.add(payment)
        session3.commit()  # ⚠️ Committing immediately!
        print(f"✅ Payment recorded")
        
        return order.id
        
    except Exception as e:
        print(f"❌ Error: {e}")
        # TODO: What happens here? 
        # The order was already created and committed!
        # We have an order with no payment!
        return None
    finally:
        session1.close()
        session2.close()
        session3.close()


def place_order_fixed(customer_name, product_id, quantity):
    """
    Task 2: Fix the function above to be atomic.
    
    Implement this function so that ALL operations succeed together
    or ALL operations fail together.
    
    HINTS:
    - Use only ONE session
    - Validate BEFORE making any changes
    - Commit only at the end
    - Use try-except with rollback
    """
    # TODO: Implement atomic transaction
    pass


def verify_database_state():
    """
    Task 3: Check the database state after failed transactions
    
    After running place_order_broken with invalid data,
    check what's in the database. You'll find orphaned orders!
    """
    with Session(engine) as session:
        # TODO: Query all orders
        
        # TODO: Query all payments
        
        # TODO: Find orders without payments
        
        # TODO: Calculate total stock
        
        pass


def test_atomicity():
    """
    Task 4: Write tests to verify atomicity
    
    Test both the broken and fixed versions.
    """
    print("\n" + "=" * 60)
    print("Testing Atomicity")
    print("=" * 60)
    
    # Test 1: Valid order (should succeed)
    print("\n📝 Test 1: Valid order")
    # TODO: Call place_order_fixed with valid data
    
    # Test 2: Invalid order - insufficient stock (should fail completely)
    print("\n📝 Test 2: Invalid order - insufficient stock")
    # TODO: Call place_order_fixed with quantity > stock
    
    # Test 3: Verify no partial data
    print("\n📝 Test 3: Verify database state")
    # TODO: Verify that failed order didn't create any records
    
    pass


def main():
    """Run all tasks"""
    print("=" * 60)
    print("Exercise 1: Atomicity")
    print("=" * 60)
    
    setup_initial_data()
    
    print("\n--- Demonstrating BROKEN (non-atomic) version ---")
    print("Attempting to order 100 Laptops (we only have 10)...")
    place_order_broken("Alice", 1, 100)
    
    print("\n--- Checking database state ---")
    verify_database_state()
    
    print("\n--- Testing FIXED (atomic) version ---")
    # Uncomment when you've implemented place_order_fixed:
    # test_atomicity()


if __name__ == "__main__":
    main()


# QUESTIONS TO ANSWER:
# 
# Q1: What happened when place_order_broken failed?
# A: 
#
# Q2: Why is this a problem in a real application?
# A: 
#
# Q3: How does using a single session and single commit fix the issue?
# A: 
#
# Q4: What would happen if the database server crashed between step 1 and 2?
# A: 

