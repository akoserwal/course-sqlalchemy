# Project 1: E-commerce Order Management System

**Duration**: 60-90 minutes  
**Difficulty**: Medium-Advanced

## 📋 Project Overview

Build a complete e-commerce backend system that handles products, shopping carts, orders, and inventory management. This project emphasizes ACID properties and transaction management.

## 🎯 Learning Objectives

- Design a normalized database schema
- Implement complex Many-to-Many relationships
- Handle transactions correctly
- Maintain inventory consistency
- Prevent race conditions

## 📐 Requirements

### Functional Requirements

1. **Product Management**
   - Add, update, delete products
   - Track product inventory
   - Support product categories
   - Handle product variants (size, color)

2. **Shopping Cart**
   - Add items to cart
   - Update quantities
   - Remove items
   - Calculate cart total

3. **Order Processing**
   - Convert cart to order
   - Deduct inventory atomically
   - Create order line items
   - Calculate order total with tax

4. **Inventory Management**
   - Track stock levels
   - Prevent overselling
   - Handle low stock alerts
   - Support restocking

5. **Payment Processing**
   - Record payment information
   - Track payment status
   - Handle refunds

### Non-Functional Requirements

1. **ACID Compliance**
   - Orders must be atomic (all items or nothing)
   - Inventory must remain consistent
   - Concurrent orders must not cause race conditions
   - Completed orders must be durable

2. **Performance**
   - Efficient queries with proper joins
   - No N+1 query problems
   - Proper indexing

3. **Data Integrity**
   - Foreign key constraints
   - Check constraints (stock >= 0, price > 0)
   - Unique constraints where appropriate

## 🗂️ Database Schema Design

### Entity-Relationship Overview

```
Category 1───M Product 1───M OrderItem M───1 Order
                    1                           1
                    │                           │
                    M                           │
              CartItem M───1 Cart 1───1 User ──┘
                                       1
                                       │
                                       M
                                   Address
                                       1
                                       │
                                       1
                                   Payment
```

### Tables to Implement

#### 1. Users
- id (PK)
- email (unique)
- username (unique)
- password_hash
- first_name
- last_name
- created_at
- is_active

#### 2. Categories
- id (PK)
- name
- description
- parent_id (FK to Categories - for nested categories)

#### 3. Products
- id (PK)
- category_id (FK)
- name
- description
- price (CHECK > 0)
- stock_quantity (CHECK >= 0)
- sku (unique)
- is_active
- created_at
- updated_at

#### 4. Carts
- id (PK)
- user_id (FK)
- created_at
- updated_at

#### 5. CartItems
- id (PK)
- cart_id (FK)
- product_id (FK)
- quantity (CHECK > 0)
- added_at

#### 6. Orders
- id (PK)
- user_id (FK)
- status (PENDING, PROCESSING, SHIPPED, DELIVERED, CANCELLED)
- total_amount
- tax_amount
- shipping_amount
- created_at
- updated_at

#### 7. OrderItems
- id (PK)
- order_id (FK)
- product_id (FK)
- quantity
- price_at_purchase (store price at time of order)
- subtotal

#### 8. Payments
- id (PK)
- order_id (FK)
- amount
- payment_method
- status (PENDING, COMPLETED, FAILED, REFUNDED)
- transaction_id
- created_at

#### 9. Addresses
- id (PK)
- user_id (FK)
- type (BILLING, SHIPPING)
- street
- city
- state
- postal_code
- country
- is_default

## 💻 Implementation Tasks

### Task 1: Define Models (20 min)

Create SQLAlchemy models for all entities with:
- Proper data types
- Constraints (CHECK, UNIQUE, NOT NULL)
- Relationships with appropriate lazy loading
- Indexes on foreign keys and commonly queried fields

**File**: `models.py`

### Task 2: Implement Cart Operations (15 min)

Create a CartService with methods:
- `add_to_cart(user_id, product_id, quantity)`
- `update_cart_item(cart_item_id, quantity)`
- `remove_from_cart(cart_item_id)`
- `get_cart_total(cart_id)`
- `clear_cart(cart_id)`

**File**: `cart_service.py`

### Task 3: Implement Order Processing (25 min)

Create an OrderService with methods:
- `create_order_from_cart(user_id, cart_id, payment_method)`
  - Validate cart is not empty
  - Check all products have sufficient stock
  - Create order atomically:
    - Create Order record
    - Create OrderItems from CartItems
    - Deduct inventory
    - Clear cart
    - Create Payment record
  - Use proper transaction handling
- `cancel_order(order_id)`
  - Restore inventory
  - Update payment status

**File**: `order_service.py`

### Task 4: Implement Inventory Management (15 min)

Create an InventoryService with methods:
- `check_availability(product_id, quantity)`
- `reserve_stock(product_id, quantity)` (with locking)
- `release_stock(product_id, quantity)`
- `get_low_stock_products(threshold=10)`

**File**: `inventory_service.py`

### Task 5: Write Tests (15 min)

Test critical scenarios:
- Adding items to cart
- Creating order with sufficient stock
- Attempting order with insufficient stock (should fail)
- Concurrent orders for same product
- Order cancellation restores inventory

**File**: `test_ecommerce.py`

## 🧪 Test Scenarios

### Scenario 1: Happy Path
```python
# User adds items to cart
# User checks out
# Order is created successfully
# Inventory is reduced
# Cart is cleared
```

### Scenario 2: Insufficient Stock
```python
# User tries to order 100 items
# Only 10 items in stock
# Order creation should fail
# No changes to database (atomicity)
```

### Scenario 3: Concurrent Orders
```python
# Product has 10 items in stock
# User A orders 8 items
# User B orders 5 items (simultaneously)
# Only one order should succeed
# Or both succeed with correct quantities (8 + 5 = 13 items required, but only 10 available)
```

### Scenario 4: Order Cancellation
```python
# Create an order (inventory reduced)
# Cancel the order
# Inventory should be restored
```

## 🚀 Starter Code

**File**: `main.py`

```python
"""
E-commerce Order Management System
Complete this implementation following the requirements above.
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, CheckConstraint, Enum
from sqlalchemy.orm import declarative_base, relationship, Session
from datetime import datetime
import enum

Base = declarative_base()

# TODO: Define your models here

class OrderStatus(enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

class PaymentStatus(enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"

# Example model structure (complete this):
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    username = Column(String, unique=True, nullable=False)
    # TODO: Add remaining fields
    # TODO: Add relationships

# TODO: Implement remaining models

# Services

class CartService:
    def __init__(self, session):
        self.session = session
    
    def add_to_cart(self, user_id, product_id, quantity):
        """Add item to user's cart"""
        # TODO: Implement
        pass
    
    # TODO: Implement other methods

class OrderService:
    def __init__(self, session):
        self.session = session
    
    def create_order_from_cart(self, user_id, cart_id, payment_method):
        """Create order from cart - must be atomic!"""
        # TODO: Implement with proper transaction handling
        pass
    
    # TODO: Implement other methods

class InventoryService:
    def __init__(self, session):
        self.session = session
    
    def check_availability(self, product_id, quantity):
        """Check if product has sufficient stock"""
        # TODO: Implement
        pass
    
    # TODO: Implement other methods

def main():
    # Setup
    engine = create_engine('sqlite:///ecommerce.db', echo=True)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # TODO: Test your implementation
        pass

if __name__ == "__main__":
    main()
```

## ✅ Completion Checklist

- [ ] All models defined with proper relationships
- [ ] Cart operations working
- [ ] Order creation is atomic
- [ ] Inventory is properly managed
- [ ] Concurrent operations handled safely
- [ ] Tests pass
- [ ] Code is documented

## 🎓 Reflection Questions

After completing the project, answer these:

1. How did you ensure atomicity when creating orders?
2. How did you prevent race conditions in inventory management?
3. What isolation level did you use and why?
4. How would you optimize the checkout process for high traffic?
5. What indexes would you add for better performance?

## 📚 Solution

A complete solution is available in `solution/` directory, but try to implement it yourself first!

---

**Good luck! 🚀**

