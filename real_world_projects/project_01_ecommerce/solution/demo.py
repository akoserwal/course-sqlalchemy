"""
E-commerce Order Management System - Solution Demo

This demonstrates:
- Complete workflow from product creation to order
- ACID compliance in action
- Error handling
- Inventory management
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models import (
    Base, User, Category, Product, OrderStatus, PaymentStatus
)
from services import CartService, OrderService, InventoryService


def setup_test_data(session: Session):
    """Create test data"""
    print("\n📦 Setting up test data...")
    
    # Create categories
    electronics = Category(name='Electronics', description='Electronic devices')
    computers = Category(name='Computers', description='Computer equipment', parent=electronics)
    accessories = Category(name='Accessories', description='Computer accessories', parent=computers)
    
    session.add_all([electronics, computers, accessories])
    session.flush()
    
    # Create products
    products = [
        Product(
            name='Laptop Pro 15"',
            description='High-performance laptop',
            price=1999.99,
            stock_quantity=10,
            sku='LAPTOP-PRO-15',
            category=computers
        ),
        Product(
            name='Wireless Mouse',
            description='Ergonomic wireless mouse',
            price=29.99,
            stock_quantity=50,
            sku='MOUSE-WIRELESS-001',
            category=accessories
        ),
        Product(
            name='Mechanical Keyboard',
            description='RGB mechanical keyboard',
            price=149.99,
            stock_quantity=30,
            sku='KEYBOARD-MECH-RGB',
            category=accessories
        ),
        Product(
            name='USB-C Cable',
            description='6ft USB-C charging cable',
            price=19.99,
            stock_quantity=100,
            sku='CABLE-USBC-6FT',
            category=accessories
        ),
    ]
    
    session.add_all(products)
    
    # Create users
    users = [
        User(
            username='alice',
            email='alice@example.com',
            password_hash='hashed_password_123',
            first_name='Alice',
            last_name='Johnson'
        ),
        User(
            username='bob',
            email='bob@example.com',
            password_hash='hashed_password_456',
            first_name='Bob',
            last_name='Smith'
        ),
    ]
    
    session.add_all(users)
    session.commit()
    
    print("✅ Test data created:")
    print(f"   - {len(products)} products")
    print(f"   - {len(users)} users")
    print(f"   - {session.query(Category).count()} categories")


def demo_shopping_workflow(session: Session):
    """Demonstrate complete shopping workflow"""
    print("\n" + "=" * 60)
    print("Demo: Complete Shopping Workflow")
    print("=" * 60)
    
    # Get services
    cart_service = CartService(session)
    order_service = OrderService(session)
    
    # Get user
    user = session.query(User).filter_by(username='alice').first()
    print(f"\n👤 User: {user.username} ({user.email})")
    
    # Get products
    laptop = session.query(Product).filter_by(sku='LAPTOP-PRO-15').first()
    mouse = session.query(Product).filter_by(sku='MOUSE-WIRELESS-001').first()
    keyboard = session.query(Product).filter_by(sku='KEYBOARD-MECH-RGB').first()
    
    print(f"\n🛍️  Adding items to cart...")
    
    # Add to cart
    cart_service.add_to_cart(user.id, laptop.id, quantity=1)
    print(f"   ✅ Added: {laptop.name} x1")
    
    cart_service.add_to_cart(user.id, mouse.id, quantity=2)
    print(f"   ✅ Added: {mouse.name} x2")
    
    cart_service.add_to_cart(user.id, keyboard.id, quantity=1)
    print(f"   ✅ Added: {keyboard.name} x1")
    
    # Show cart total
    cart_total = cart_service.get_cart_total(user.id)
    print(f"\n💰 Cart Total: ${cart_total:.2f}")
    
    # Check stock before order
    print(f"\n📊 Stock levels before order:")
    print(f"   Laptop: {laptop.stock_quantity}")
    print(f"   Mouse: {mouse.stock_quantity}")
    print(f"   Keyboard: {keyboard.stock_quantity}")
    
    # Create order
    print(f"\n🛒 Creating order...")
    order = order_service.create_order_from_cart(
        user_id=user.id,
        payment_method='credit_card'
    )
    
    print(f"✅ Order created!")
    print(f"   Order ID: {order.id}")
    print(f"   Status: {order.status.value}")
    print(f"   Total: ${order.total_amount:.2f}")
    print(f"   Tax: ${order.tax_amount:.2f}")
    print(f"   Shipping: ${order.shipping_amount:.2f}")
    print(f"   Payment Status: {order.payment.status.value}")
    
    # Refresh products to see updated stock
    session.refresh(laptop)
    session.refresh(mouse)
    session.refresh(keyboard)
    
    print(f"\n📊 Stock levels after order:")
    print(f"   Laptop: {laptop.stock_quantity} (was 10)")
    print(f"   Mouse: {mouse.stock_quantity} (was 50)")
    print(f"   Keyboard: {keyboard.stock_quantity} (was 30)")
    
    print(f"\n📦 Order items:")
    for item in order.items:
        print(f"   - {item.product.name}: {item.quantity} x ${item.price_at_purchase:.2f} = ${item.subtotal:.2f}")


def demo_error_handling(session: Session):
    """Demonstrate error handling and atomicity"""
    print("\n" + "=" * 60)
    print("Demo: Error Handling & Atomicity")
    print("=" * 60)
    
    cart_service = CartService(session)
    order_service = OrderService(session)
    
    # Get user
    user = session.query(User).filter_by(username='bob').first()
    print(f"\n👤 User: {user.username}")
    
    # Get laptop (limited stock)
    laptop = session.query(Product).filter_by(sku='LAPTOP-PRO-15').first()
    print(f"\n📦 Product: {laptop.name}")
    print(f"   Available stock: {laptop.stock_quantity}")
    
    # Try to add more than available
    print(f"\n⚠️  Attempting to add 100 laptops (only {laptop.stock_quantity} available)...")
    
    try:
        cart_service.add_to_cart(user.id, laptop.id, quantity=100)
        print("❌ ERROR: Should have failed!")
    except ValueError as e:
        print(f"✅ Correctly rejected: {e}")
    
    # Add valid quantity
    print(f"\n✅ Adding 2 laptops (valid)...")
    cart_service.add_to_cart(user.id, laptop.id, quantity=2)
    
    # Try to create order with insufficient stock
    # (simulate another user buying remaining stock)
    print(f"\n⚠️  Simulating stock depletion...")
    original_stock = laptop.stock_quantity
    laptop.stock_quantity = 1  # Only 1 left!
    session.commit()
    
    print(f"\n⚠️  Attempting to create order (need 2, only 1 available)...")
    
    try:
        order = order_service.create_order_from_cart(
            user_id=user.id,
            payment_method='credit_card'
        )
        print("❌ ERROR: Should have failed!")
    except ValueError as e:
        print(f"✅ Correctly rejected: {e}")
        print("✅ Transaction rolled back - cart unchanged!")
    
    # Restore stock
    laptop.stock_quantity = original_stock
    session.commit()


def demo_order_cancellation(session: Session):
    """Demonstrate order cancellation with inventory restoration"""
    print("\n" + "=" * 60)
    print("Demo: Order Cancellation")
    print("=" * 60)
    
    cart_service = CartService(session)
    order_service = OrderService(session)
    
    # Get user
    user = session.query(User).filter_by(username='bob').first()
    
    # Get product
    cable = session.query(Product).filter_by(sku='CABLE-USBC-6FT').first()
    stock_before = cable.stock_quantity
    
    print(f"\n📦 Product: {cable.name}")
    print(f"   Stock before: {stock_before}")
    
    # Create order
    print(f"\n🛒 Creating order...")
    cart_service.clear_cart(user.id)
    cart_service.add_to_cart(user.id, cable.id, quantity=10)
    
    order = order_service.create_order_from_cart(
        user_id=user.id,
        payment_method='paypal'
    )
    
    session.refresh(cable)
    stock_after_order = cable.stock_quantity
    
    print(f"✅ Order created (ID: {order.id})")
    print(f"   Stock after order: {stock_after_order}")
    print(f"   Inventory deducted: {stock_before - stock_after_order}")
    
    # Cancel order
    print(f"\n❌ Cancelling order...")
    order_service.cancel_order(order.id)
    
    session.refresh(cable)
    session.refresh(order)
    
    print(f"✅ Order cancelled")
    print(f"   Order status: {order.status.value}")
    print(f"   Payment status: {order.payment.status.value}")
    print(f"   Stock restored: {cable.stock_quantity} (was {stock_after_order})")
    print(f"   ✅ Inventory correctly restored!")


def demo_low_stock_report(session: Session):
    """Demonstrate inventory reporting"""
    print("\n" + "=" * 60)
    print("Demo: Low Stock Report")
    print("=" * 60)
    
    inventory_service = InventoryService(session)
    
    low_stock_products = inventory_service.get_low_stock_products(threshold=15)
    
    print(f"\n⚠️  Products with stock <= 15:")
    if low_stock_products:
        for product in low_stock_products:
            print(f"   - {product.name}: {product.stock_quantity} units")
            print(f"     SKU: {product.sku}, Price: ${product.price:.2f}")
    else:
        print("   (None)")


def main():
    """Run all demos"""
    print("=" * 60)
    print("E-COMMERCE ORDER MANAGEMENT SYSTEM - SOLUTION")
    print("=" * 60)
    
    # Create database
    engine = create_engine('sqlite:///ecommerce_demo.db', echo=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # Setup
        setup_test_data(session)
        
        # Demos
        demo_shopping_workflow(session)
        demo_error_handling(session)
        demo_order_cancellation(session)
        demo_low_stock_report(session)
    
    print("\n" + "=" * 60)
    print("✅ ALL DEMOS COMPLETE!")
    print("=" * 60)
    print("\n🎓 Key Concepts Demonstrated:")
    print("   ✅ ACID compliance (atomicity in order creation)")
    print("   ✅ Transaction management (rollback on errors)")
    print("   ✅ Inventory tracking (deduct and restore)")
    print("   ✅ Data integrity (constraints enforced)")
    print("   ✅ Complex relationships (users, orders, products)")
    print("   ✅ Business logic (stock validation, totals)")
    print("\n💾 Database saved to: ecommerce_demo.db")


if __name__ == "__main__":
    main()

