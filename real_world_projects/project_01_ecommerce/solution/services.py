"""
E-commerce Order Management System - Solution
Business Logic Services

This demonstrates:
- Transaction management
- ACID compliance
- Error handling
- Inventory management
- Complex business logic
"""

from sqlalchemy.orm import Session
from sqlalchemy import select
from models import (
    User, Category, Product, Cart, CartItem, 
    Order, OrderItem, Payment, Address,
    OrderStatus, PaymentStatus
)
from decimal import Decimal


class CartService:
    """Shopping cart operations"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_or_create_cart(self, user_id: int) -> Cart:
        """Get user's cart or create if doesn't exist"""
        cart = self.session.query(Cart).filter_by(user_id=user_id).first()
        if not cart:
            cart = Cart(user_id=user_id)
            self.session.add(cart)
            self.session.flush()
        return cart
    
    def add_to_cart(self, user_id: int, product_id: int, quantity: int = 1) -> CartItem:
        """
        Add product to cart
        
        Business rules:
        - Check product exists and is active
        - Check sufficient stock
        - Update quantity if already in cart
        """
        # Get or create cart
        cart = self.get_or_create_cart(user_id)
        
        # Check product
        product = self.session.get(Product, product_id)
        if not product:
            raise ValueError(f"Product {product_id} not found")
        
        if not product.is_active:
            raise ValueError(f"Product '{product.name}' is not available")
        
        if product.stock_quantity < quantity:
            raise ValueError(
                f"Insufficient stock for '{product.name}'. "
                f"Available: {product.stock_quantity}, Requested: {quantity}"
            )
        
        # Check if already in cart
        cart_item = self.session.query(CartItem).filter_by(
            cart_id=cart.id,
            product_id=product_id
        ).first()
        
        if cart_item:
            # Update quantity
            new_quantity = cart_item.quantity + quantity
            if product.stock_quantity < new_quantity:
                raise ValueError(f"Insufficient stock. Maximum quantity: {product.stock_quantity}")
            cart_item.quantity = new_quantity
        else:
            # Add new item
            cart_item = CartItem(
                cart_id=cart.id,
                product_id=product_id,
                quantity=quantity
            )
            self.session.add(cart_item)
        
        self.session.commit()
        return cart_item
    
    def update_cart_item(self, cart_item_id: int, quantity: int) -> CartItem:
        """Update cart item quantity"""
        cart_item = self.session.get(CartItem, cart_item_id)
        if not cart_item:
            raise ValueError(f"Cart item {cart_item_id} not found")
        
        # Check stock
        if cart_item.product.stock_quantity < quantity:
            raise ValueError(
                f"Insufficient stock. Available: {cart_item.product.stock_quantity}"
            )
        
        cart_item.quantity = quantity
        self.session.commit()
        return cart_item
    
    def remove_from_cart(self, cart_item_id: int):
        """Remove item from cart"""
        cart_item = self.session.get(CartItem, cart_item_id)
        if cart_item:
            self.session.delete(cart_item)
            self.session.commit()
    
    def clear_cart(self, user_id: int):
        """Clear all items from user's cart"""
        cart = self.session.query(Cart).filter_by(user_id=user_id).first()
        if cart:
            for item in cart.items:
                self.session.delete(item)
            self.session.commit()
    
    def get_cart_total(self, user_id: int) -> float:
        """Calculate cart total"""
        cart = self.session.query(Cart).filter_by(user_id=user_id).first()
        if not cart:
            return 0.0
        return cart.total


class OrderService:
    """Order processing operations"""
    
    def __init__(self, session: Session):
        self.session = session
        self.cart_service = CartService(session)
        self.inventory_service = InventoryService(session)
    
    def create_order_from_cart(
        self, 
        user_id: int, 
        payment_method: str,
        tax_rate: float = 0.08,
        shipping_cost: float = 10.0
    ) -> Order:
        """
        Create order from cart - FULLY ATOMIC!
        
        Steps:
        1. Validate cart is not empty
        2. Check all products have sufficient stock
        3. Lock products (SELECT FOR UPDATE)
        4. Create order
        5. Create order items
        6. Deduct inventory
        7. Create payment record
        8. Clear cart
        
        All or nothing - ACID compliance!
        """
        try:
            # Get cart
            cart = self.session.query(Cart).filter_by(user_id=user_id).first()
            if not cart or not cart.items:
                raise ValueError("Cart is empty")
            
            # Validate stock availability (with locking)
            product_ids = [item.product_id for item in cart.items]
            products = self.session.execute(
                select(Product)
                .where(Product.id.in_(product_ids))
                .with_for_update()  # Lock products
            ).scalars().all()
            
            product_dict = {p.id: p for p in products}
            
            # Validate stock for each item
            for cart_item in cart.items:
                product = product_dict.get(cart_item.product_id)
                if not product:
                    raise ValueError(f"Product {cart_item.product_id} not found")
                
                if product.stock_quantity < cart_item.quantity:
                    raise ValueError(
                        f"Insufficient stock for '{product.name}'. "
                        f"Available: {product.stock_quantity}, "
                        f"Requested: {cart_item.quantity}"
                    )
            
            # Calculate totals
            subtotal = sum(item.subtotal for item in cart.items)
            tax_amount = subtotal * tax_rate
            total_amount = subtotal + tax_amount + shipping_cost
            
            # Create order
            order = Order(
                user_id=user_id,
                status=OrderStatus.PENDING,
                total_amount=total_amount,
                tax_amount=tax_amount,
                shipping_amount=shipping_cost
            )
            self.session.add(order)
            self.session.flush()  # Get order ID
            
            # Create order items and deduct inventory
            for cart_item in cart.items:
                product = product_dict[cart_item.product_id]
                
                # Create order item (with historical price!)
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=cart_item.quantity,
                    price_at_purchase=product.price,
                    subtotal=cart_item.subtotal
                )
                self.session.add(order_item)
                
                # Deduct inventory
                product.stock_quantity -= cart_item.quantity
            
            # Create payment record
            payment = Payment(
                order_id=order.id,
                amount=total_amount,
                payment_method=payment_method,
                status=PaymentStatus.PENDING
            )
            self.session.add(payment)
            
            # Clear cart
            for item in cart.items:
                self.session.delete(item)
            
            # Commit transaction (all or nothing!)
            self.session.commit()
            
            return order
            
        except Exception as e:
            # Rollback on any error
            self.session.rollback()
            raise
    
    def cancel_order(self, order_id: int):
        """
        Cancel order and restore inventory
        
        Atomic operation: restore inventory and update order status
        """
        try:
            order = self.session.get(Order, order_id)
            if not order:
                raise ValueError(f"Order {order_id} not found")
            
            if order.status != OrderStatus.PENDING:
                raise ValueError(f"Can only cancel pending orders. Current status: {order.status.value}")
            
            # Restore inventory
            for item in order.items:
                product = self.session.get(Product, item.product_id)
                product.stock_quantity += item.quantity
            
            # Update order status
            order.status = OrderStatus.CANCELLED
            
            # Update payment status
            if order.payment:
                order.payment.status = PaymentStatus.REFUNDED
            
            self.session.commit()
            
        except Exception as e:
            self.session.rollback()
            raise
    
    def update_order_status(self, order_id: int, new_status: OrderStatus):
        """Update order status"""
        order = self.session.get(Order, order_id)
        if not order:
            raise ValueError(f"Order {order_id} not found")
        
        order.status = new_status
        self.session.commit()


class InventoryService:
    """Inventory management operations"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def check_availability(self, product_id: int, quantity: int) -> bool:
        """Check if product has sufficient stock"""
        product = self.session.get(Product, product_id)
        if not product:
            return False
        return product.stock_quantity >= quantity
    
    def reserve_stock(self, product_id: int, quantity: int):
        """
        Reserve stock (with locking)
        
        Used for shopping cart items to prevent overselling
        """
        product = self.session.execute(
            select(Product)
            .where(Product.id == product_id)
            .with_for_update()
        ).scalar_one_or_none()
        
        if not product:
            raise ValueError(f"Product {product_id} not found")
        
        if product.stock_quantity < quantity:
            raise ValueError(
                f"Insufficient stock. Available: {product.stock_quantity}, "
                f"Requested: {quantity}"
            )
        
        product.stock_quantity -= quantity
        self.session.commit()
    
    def release_stock(self, product_id: int, quantity: int):
        """Release reserved stock"""
        product = self.session.get(Product, product_id)
        if product:
            product.stock_quantity += quantity
            self.session.commit()
    
    def get_low_stock_products(self, threshold: int = 10):
        """Get products with low stock"""
        return self.session.query(Product)\
            .filter(Product.stock_quantity <= threshold)\
            .filter(Product.is_active == True)\
            .all()
    
    def restock_product(self, product_id: int, quantity: int):
        """Add stock to product"""
        product = self.session.get(Product, product_id)
        if not product:
            raise ValueError(f"Product {product_id} not found")
        
        product.stock_quantity += quantity
        self.session.commit()

