"""
Exercise 3: Optimistic Locking with Version Columns

Learn to handle concurrent modifications using optimistic locking:
- Version column pattern
- Detect concurrent modifications
- Handle conflicts gracefully
- When to use optimistic vs pessimistic
- Retry strategies
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, event
from sqlalchemy.orm import declarative_base, Session
from datetime import datetime
import threading
import time

Base = declarative_base()


class Product(Base):
    """Product with version column for optimistic locking"""
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    price = Column(Float)
    stock = Column(Integer)
    version = Column(Integer, default=1, nullable=False)  # Version column!
    
    def __repr__(self):
        return f"<Product(name='{self.name}', price={self.price}, stock={self.stock}, v={self.version})>"


class Document(Base):
    """Document with timestamp-based optimistic locking"""
    __tablename__ = 'documents'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    content = Column(String)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Document(title='{self.title}', updated={self.updated_at})>"


# ============================================================================
# PROBLEM: Concurrent Modifications Without Detection
# ============================================================================

def demonstrate_undetected_conflict():
    """
    Show how concurrent modifications can overwrite each other
    
    Scenario:
    1. User A reads product (price=100, stock=10)
    2. User B reads product (price=100, stock=10)
    3. User A updates price to 90
    4. User B updates stock to 5
    5. Result: B's update overwrites A's price change!
    """
    print("\n=== Problem: Undetected Concurrent Modification ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create product
    with Session(engine) as session:
        product = Product(id=1, name="Widget", price=100, stock=10, version=1)
        session.add(product)
        session.commit()
    
    def update_price():
        """Update price"""
        with Session(engine) as session:
            product = session.get(Product, 1)
            original_stock = product.stock
            print(f"   [TX-A] Read: price={product.price}, stock={product.stock}, v={product.version}")
            
            time.sleep(0.2)  # Let TX-B read
            
            product.price = 90  # Update price only
            session.commit()
            print(f"   [TX-A] Updated price to 90")
            
            # Check if stock was preserved
            session.expire(product)
            session.refresh(product)
            if product.stock != original_stock:
                print(f"   [TX-A] ⚠️  Stock changed unexpectedly!")
    
    def update_stock():
        """Update stock"""
        time.sleep(0.1)  # Start after TX-A
        
        with Session(engine) as session:
            product = session.get(Product, 1)
            original_price = product.price
            print(f"   [TX-B] Read: price={product.price}, stock={product.stock}, v={product.version}")
            
            time.sleep(0.2)
            
            product.stock = 5  # Update stock only
            session.commit()
            print(f"   [TX-B] Updated stock to 5")
            
            # Check if price was preserved
            session.expire(product)
            session.refresh(product)
            if product.price != original_price:
                print(f"   [TX-B] ⚠️  Price changed unexpectedly!")
    
    # Run concurrent updates
    t1 = threading.Thread(target=update_price)
    t2 = threading.Thread(target=update_stock)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    # Check final state
    with Session(engine) as session:
        product = session.get(Product, 1)
        print(f"\n   Final state: price={product.price}, stock={product.stock}")
        print(f"   ⚠️  One update may have been lost!")


# ============================================================================
# SOLUTION: Version Column
# ============================================================================

def demonstrate_optimistic_locking():
    """
    Use version column to detect concurrent modifications
    
    How it works:
    1. Read record with version (e.g., version=1)
    2. Update includes WHERE version=1
    3. If version changed (now 2), update affects 0 rows
    4. SQLAlchemy raises StaleDataError
    5. Application can retry or handle conflict
    """
    print("\n=== Solution: Optimistic Locking (Version Column) ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Enable version_id_col (SQLAlchemy's optimistic locking)
    # Note: Need to use mapper configuration
    from sqlalchemy.orm import configure_mappers
    
    # Create product
    with Session(engine) as session:
        product = Product(id=1, name="Widget", price=100, stock=10)
        session.add(product)
        session.commit()
        print(f"   Created product: {product}")
    
    results = {'tx_a_success': False, 'tx_b_success': False, 'conflict_detected': False}
    
    def update_price_with_version():
        """Update price with version check"""
        with Session(engine) as session:
            product = session.get(Product, 1)
            original_version = product.version
            print(f"   [TX-A] Read: version={product.version}")
            
            time.sleep(0.3)  # Let TX-B commit first
            
            try:
                # Manually check version (simulating optimistic locking)
                product.price = 90
                
                # Update with version check
                rows_updated = session.execute(
                    Product.__table__.update()
                    .where(Product.id == 1)
                    .where(Product.version == original_version)
                    .values(price=90, version=original_version + 1)
                ).rowcount
                
                session.commit()
                
                if rows_updated == 0:
                    print(f"   [TX-A] ⚠️  Conflict detected! Version changed")
                    results['conflict_detected'] = True
                else:
                    print(f"   [TX-A] Updated successfully")
                    results['tx_a_success'] = True
                    
            except Exception as e:
                print(f"   [TX-A] Error: {e}")
                session.rollback()
    
    def update_stock_with_version():
        """Update stock with version check"""
        time.sleep(0.1)
        
        with Session(engine) as session:
            product = session.get(Product, 1)
            original_version = product.version
            print(f"   [TX-B] Read: version={product.version}")
            
            time.sleep(0.1)
            
            # Update with version check
            rows_updated = session.execute(
                Product.__table__.update()
                .where(Product.id == 1)
                .where(Product.version == original_version)
                .values(stock=5, version=original_version + 1)
            ).rowcount
            
            session.commit()
            
            if rows_updated > 0:
                print(f"   [TX-B] Updated successfully")
                results['tx_b_success'] = True
            else:
                print(f"   [TX-B] Conflict detected!")
    
    # Run concurrent updates
    t1 = threading.Thread(target=update_price_with_version)
    t2 = threading.Thread(target=update_stock_with_version)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    print(f"\n   TX-A success: {results['tx_a_success']}")
    print(f"   TX-B success: {results['tx_b_success']}")
    print(f"   Conflict detected: {results['conflict_detected']}")
    print(f"   ✅ Version column detected concurrent modification!")


# ============================================================================
# EXERCISE 1: Implement Retry Logic
# ============================================================================

def exercise_1_retry_on_conflict():
    """
    Implement retry logic when optimistic lock conflict detected
    
    Tasks:
    1. Detect conflict (version mismatch)
    2. Refresh data
    3. Reapply changes
    4. Retry with exponential backoff
    5. Max retries limit
    """
    print("\n=== Exercise 1: Retry on Conflict ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create product
    with Session(engine) as session:
        product = Product(id=1, name="Widget", price=100, stock=10)
        session.add(product)
        session.commit()
    
    def update_with_retry(product_id, price=None, stock=None, max_retries=3):
        """
        Update product with retry on conflict
        
        TODO: Implement retry logic
        1. Try update
        2. If version conflict, refresh and retry
        3. Use exponential backoff
        4. Return success/failure
        """
        for attempt in range(max_retries):
            try:
                with Session(engine) as session:
                    product = session.get(Product, product_id)
                    original_version = product.version
                    
                    # Apply changes
                    if price is not None:
                        product.price = price
                    if stock is not None:
                        product.stock = stock
                    
                    # TODO: Update with version check
                    # rows = session.execute(
                    #     Product.__table__.update()
                    #     .where(...)
                    #     .values(...)
                    # ).rowcount
                    
                    # TODO: Check if update succeeded
                    # if rows == 0:
                    #     raise ConflictError
                    
                    session.commit()
                    print(f"   Attempt {attempt + 1}: Success!")
                    return True
                    
            except Exception as e:
                print(f"   Attempt {attempt + 1}: Conflict, retrying...")
                if attempt < max_retries - 1:
                    backoff = 2 ** attempt * 0.1
                    time.sleep(backoff)
                else:
                    print(f"   Failed after {max_retries} attempts")
                    return False
    
    # TODO: Test with concurrent updates
    print("   💡 Implement update_with_retry and test it!")


# ============================================================================
# EXERCISE 2: Timestamp-Based Optimistic Locking
# ============================================================================

def exercise_2_timestamp_locking():
    """
    Use updated_at timestamp instead of version number
    
    Advantages:
    - No need for separate version column
    - Timestamp shows when last modified
    
    Disadvantages:
    - Clock skew issues
    - Millisecond precision needed
    - Can miss rapid updates
    """
    print("\n=== Exercise 2: Timestamp-Based Locking ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create document
    with Session(engine) as session:
        doc = Document(id=1, title="Proposal", content="Draft 1")
        session.add(doc)
        session.commit()
        print(f"   Created: {doc}")
    
    def update_with_timestamp(doc_id, new_content, expected_timestamp):
        """
        Update document if timestamp matches
        
        TODO: Implement timestamp-based locking
        1. Update WHERE updated_at = expected_timestamp
        2. If 0 rows affected, someone else modified it
        3. Handle conflict appropriately
        """
        with Session(engine) as session:
            # TODO: Update with timestamp check
            rows = session.execute(
                Document.__table__.update()
                .where(Document.id == doc_id)
                .where(Document.updated_at == expected_timestamp)
                .values(content=new_content, updated_at=datetime.utcnow())
            ).rowcount
            
            session.commit()
            
            if rows == 0:
                print(f"   ⚠️  Conflict! Document was modified by someone else")
                return False
            else:
                print(f"   ✅ Updated successfully")
                return True
    
    # Test it
    with Session(engine) as session:
        doc = session.get(Document, 1)
        timestamp = doc.updated_at
    
    success = update_with_timestamp(1, "Draft 2", timestamp)
    print(f"   Update result: {success}")


# ============================================================================
# EXERCISE 3: Compare Optimistic vs Pessimistic
# ============================================================================

def exercise_3_compare_strategies():
    """
    Compare optimistic and pessimistic locking strategies
    """
    print("\n=== Exercise 3: Optimistic vs Pessimistic ===")
    
    print("\n📊 Comparison Table:")
    print("\n| Aspect | Optimistic | Pessimistic |")
    print("|--------|-----------|-------------|")
    print("| Conflicts | Detected after | Prevented before |")
    print("| Performance | Better (no locks) | Worse (locks wait) |")
    print("| Concurrency | Higher | Lower |")
    print("| Complexity | Handle conflicts | Manage locks |")
    print("| Best for | Low conflict rate | High conflict rate |")
    print("| Overhead | Version check | Lock management |")
    print("| Failure mode | Retry logic | Deadlocks |")
    
    print("\n🎯 Use Optimistic When:")
    print("   • Conflicts are rare (< 5% of updates)")
    print("   • Read-heavy workload")
    print("   • Long-running transactions")
    print("   • Maximum concurrency needed")
    print("   • Can retry failed updates")
    print("   Example: Product catalog, blog posts")
    
    print("\n🎯 Use Pessimistic When:")
    print("   • Conflicts are common (> 20% of updates)")
    print("   • Write-heavy workload")
    print("   • Short transactions")
    print("   • Cannot afford retries")
    print("   • Strong consistency required")
    print("   Example: Bank transfers, inventory allocation")
    
    # TODO: Implement performance comparison
    # Measure throughput of optimistic vs pessimistic under different conflict rates


# ============================================================================
# EXERCISE 4: Hybrid Approach
# ============================================================================

def exercise_4_hybrid_locking():
    """
    Combine optimistic and pessimistic locking
    
    Strategy:
    1. Use optimistic by default (better performance)
    2. Fallback to pessimistic if conflicts detected
    3. Provides good performance with safety
    """
    print("\n=== Exercise 4: Hybrid Locking ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create product
    with Session(engine) as session:
        product = Product(id=1, name="Hot Item", price=100, stock=10)
        session.add(product)
        session.commit()
    
    def update_hybrid(product_id, stock_delta, max_retries=3):
        """
        Try optimistic first, fall back to pessimistic
        
        TODO: Implement hybrid strategy
        1. Attempt optimistic update
        2. If conflict detected X times, switch to pessimistic
        3. Use SELECT FOR UPDATE
        """
        for attempt in range(max_retries):
            try:
                with Session(engine) as session:
                    if attempt < 2:
                        # Try optimistic
                        print(f"   Attempt {attempt + 1}: Optimistic")
                        product = session.get(Product, product_id)
                        original_version = product.version
                        
                        product.stock += stock_delta
                        
                        # Check version on commit
                        # (simplified - real implementation would use mapper)
                        session.commit()
                        return True
                    else:
                        # Fall back to pessimistic
                        print(f"   Attempt {attempt + 1}: Pessimistic (fallback)")
                        from sqlalchemy import select
                        
                        stmt = select(Product).where(Product.id == product_id).with_for_update()
                        product = session.execute(stmt).scalar_one()
                        
                        product.stock += stock_delta
                        session.commit()
                        return True
                        
            except Exception as e:
                print(f"   Conflict on attempt {attempt + 1}")
                if attempt >= max_retries - 1:
                    return False
    
    print("   💡 Hybrid approach: Start optimistic, fall back to pessimistic")


# ============================================================================
# EXERCISE 5: Conflict Resolution Strategies
# ============================================================================

def exercise_5_conflict_resolution():
    """
    Different strategies for handling conflicts
    """
    print("\n=== Exercise 5: Conflict Resolution Strategies ===")
    
    print("\n1️⃣  Abort (Fail)")
    print("   • Return error to user")
    print("   • User retries manually")
    print("   • Simple but poor UX")
    
    print("\n2️⃣  Retry Automatically")
    print("   • Refresh data and reapply")
    print("   • Works if changes are independent")
    print("   • May fail if changes conflict")
    
    print("\n3️⃣  Last Write Wins")
    print("   • Overwrite previous changes")
    print("   • Simple but loses data")
    print("   • OK for some use cases (cache, logs)")
    
    print("\n4️⃣  Merge Changes")
    print("   • Combine both changes intelligently")
    print("   • Complex to implement")
    print("   • Best UX (e.g., Git)")
    
    print("\n5️⃣  Manual Resolution")
    print("   • Show conflict to user")
    print("   • User decides what to keep")
    print("   • Best for important data")
    
    # TODO: Implement examples of each strategy


# ============================================================================
# REFLECTION QUESTIONS
# ============================================================================

REFLECTION_QUESTIONS = """
1. When is optimistic locking better than pessimistic?
   Hint: Consider conflict rate and transaction length

2. What happens if two transactions read same version and both update?
   Hint: One succeeds, one fails and retries

3. How do you handle a conflict detected by optimistic locking?
   Hint: Multiple strategies - retry, merge, abort

4. Can you use optimistic locking with pessimistic locking?
   Hint: Yes! Hybrid approach

5. What's the downside of version columns?
   Hint: Extra column, need to handle conflicts

6. How does timestamp-based locking differ from version-based?
   Hint: Clock skew, precision issues
"""


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 3: Optimistic Locking")
    print("=" * 60)
    
    demonstrate_undetected_conflict()
    demonstrate_optimistic_locking()
    exercise_1_retry_on_conflict()
    exercise_2_timestamp_locking()
    exercise_3_compare_strategies()
    exercise_4_hybrid_locking()
    exercise_5_conflict_resolution()
    
    print("\n" + "=" * 60)
    print("REFLECTION QUESTIONS")
    print("=" * 60)
    print(REFLECTION_QUESTIONS)
    
    print("\n💡 Key Takeaways:")
    print("   • Optimistic locking detects conflicts after they happen")
    print("   • Version column is the standard approach")
    print("   • Retry logic handles most conflicts automatically")
    print("   • Choose strategy based on conflict rate")
    print("   • Optimistic = better performance, Pessimistic = simpler logic")
    print("   • Hybrid approach combines benefits of both")

