"""
E-commerce Order Management System - Solution
Models Definition

This demonstrates best practices for:
- Complex relationships (One-to-Many, Many-to-Many)
- Constraints and validation
- Proper indexing
- Cascade behavior
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Boolean, 
    DateTime, ForeignKey, CheckConstraint, UniqueConstraint, Index, Enum
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()


class OrderStatus(enum.Enum):
    """Order status enum"""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class PaymentStatus(enum.Enum):
    """Payment status enum"""
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"


class User(Base):
    """User model"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(50))
    last_name = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    cart = relationship('Cart', back_populates='user', uselist=False, cascade='all, delete-orphan')
    orders = relationship('Order', back_populates='user', cascade='all, delete-orphan')
    addresses = relationship('Address', back_populates='user', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<User(username='{self.username}', email='{self.email}')>"


class Category(Base):
    """Product category with self-referential relationship for nested categories"""
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(500))
    parent_id = Column(Integer, ForeignKey('categories.id'))
    
    # Self-referential relationship
    parent = relationship('Category', remote_side=[id], backref='subcategories')
    products = relationship('Product', back_populates='category')
    
    def __repr__(self):
        return f"<Category(name='{self.name}')>"


class Product(Base):
    """Product model with constraints"""
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(String(1000))
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, nullable=False, default=0)
    sku = Column(String(50), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    category = relationship('Category', back_populates='products')
    cart_items = relationship('CartItem', back_populates='product')
    order_items = relationship('OrderItem', back_populates='product')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('price > 0', name='positive_price'),
        CheckConstraint('stock_quantity >= 0', name='non_negative_stock'),
        Index('idx_product_name', 'name'),
        Index('idx_product_category', 'category_id'),
    )
    
    def __repr__(self):
        return f"<Product(name='{self.name}', price={self.price}, stock={self.stock_quantity})>"


class Cart(Base):
    """Shopping cart - one per user"""
    __tablename__ = 'carts'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship('User', back_populates='cart')
    items = relationship('CartItem', back_populates='cart', cascade='all, delete-orphan')
    
    @property
    def total(self):
        """Calculate cart total"""
        return sum(item.subtotal for item in self.items)
    
    def __repr__(self):
        return f"<Cart(user_id={self.user_id}, items={len(self.items)})>"


class CartItem(Base):
    """Items in a shopping cart"""
    __tablename__ = 'cart_items'
    
    id = Column(Integer, primary_key=True)
    cart_id = Column(Integer, ForeignKey('carts.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    added_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    cart = relationship('Cart', back_populates='items')
    product = relationship('Product', back_populates='cart_items')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('quantity > 0', name='positive_quantity'),
        UniqueConstraint('cart_id', 'product_id', name='unique_cart_product'),
    )
    
    @property
    def subtotal(self):
        """Calculate item subtotal"""
        return self.product.price * self.quantity
    
    def __repr__(self):
        return f"<CartItem(product='{self.product.name}', quantity={self.quantity})>"


class Order(Base):
    """Customer order"""
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING, nullable=False)
    total_amount = Column(Float, nullable=False)
    tax_amount = Column(Float, default=0.0)
    shipping_amount = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship('User', back_populates='orders')
    items = relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')
    payment = relationship('Payment', back_populates='order', uselist=False, cascade='all, delete-orphan')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('total_amount >= 0', name='non_negative_total'),
        Index('idx_order_user', 'user_id'),
        Index('idx_order_status', 'status'),
        Index('idx_order_created', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Order(id={self.id}, user_id={self.user_id}, status={self.status.value}, total=${self.total_amount})>"


class OrderItem(Base):
    """Items in an order - stores price at time of purchase"""
    __tablename__ = 'order_items'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    price_at_purchase = Column(Float, nullable=False)  # Important: Store historical price!
    subtotal = Column(Float, nullable=False)
    
    # Relationships
    order = relationship('Order', back_populates='items')
    product = relationship('Product', back_populates='order_items')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('quantity > 0', name='positive_order_quantity'),
        CheckConstraint('price_at_purchase > 0', name='positive_price_at_purchase'),
        Index('idx_order_item_order', 'order_id'),
    )
    
    def __repr__(self):
        return f"<OrderItem(product_id={self.product_id}, quantity={self.quantity}, subtotal=${self.subtotal})>"


class Payment(Base):
    """Payment information"""
    __tablename__ = 'payments'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), unique=True, nullable=False)
    amount = Column(Float, nullable=False)
    payment_method = Column(String(50), nullable=False)  # credit_card, paypal, etc.
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    transaction_id = Column(String(100), unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    order = relationship('Order', back_populates='payment')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('amount > 0', name='positive_payment_amount'),
    )
    
    def __repr__(self):
        return f"<Payment(order_id={self.order_id}, amount=${self.amount}, status={self.status.value})>"


class Address(Base):
    """User addresses (billing/shipping)"""
    __tablename__ = 'addresses'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    type = Column(String(20), nullable=False)  # BILLING or SHIPPING
    street = Column(String(200), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(50), nullable=False)
    postal_code = Column(String(20), nullable=False)
    country = Column(String(50), nullable=False)
    is_default = Column(Boolean, default=False)
    
    # Relationships
    user = relationship('User', back_populates='addresses')
    
    def __repr__(self):
        return f"<Address(type='{self.type}', city='{self.city}', is_default={self.is_default})>"


# Database setup function
def create_database(database_url='sqlite:///ecommerce.db'):
    """Create database and all tables"""
    engine = create_engine(database_url, echo=True)
    Base.metadata.create_all(engine)
    return engine


if __name__ == "__main__":
    # Create database
    engine = create_database()
    print("\n✅ Database created successfully!")
    print("\nTables created:")
    for table_name in Base.metadata.tables.keys():
        print(f"  - {table_name}")

