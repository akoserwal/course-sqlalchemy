"""
Exercise 3: ORM vs Raw SQL - Trade-offs and When to Use Each

Explore the benefits and drawbacks of ORMs through practical examples.
Learn when to use ORM and when to drop down to raw SQL.
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, select, text
from sqlalchemy.orm import declarative_base, relationship, Session
import time

Base = declarative_base()


# ============================================================================
# MODELS
# ============================================================================

class Customer(Base):
    __tablename__ = 'customers'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    email = Column(String(100))
    orders = relationship('Order', back_populates='customer')


class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    total = Column(Float)
    customer = relationship('Customer', back_populates='orders')


# ============================================================================
# EXERCISE 1: Productivity - ORM Wins
# ============================================================================

def exercise_1_productivity():
    """
    ORM provides higher productivity for common tasks
    
    Compare code complexity for:
    - Creating records
    - Relationships
    - Updates
    - Queries
    """
    print("\n=== Exercise 1: Productivity Comparison ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        print("\n1. Creating Related Records:")
        
        # ORM Way (simple and intuitive)
        print("\n   ORM Approach:")
        customer_orm = Customer(name="John Doe", email="john@example.com")
        order1_orm = Order(total=99.99)
        order2_orm = Order(total=149.99)
        
        customer_orm.orders.append(order1_orm)
        customer_orm.orders.append(order2_orm)
        
        session.add(customer_orm)
        session.commit()
        print("   ✅ Simple, intuitive, type-safe")
        
        # Raw SQL Way (more code, manual FK management)
        print("\n   Raw SQL Approach:")
        # TODO: Write equivalent raw SQL
        # Hint: You need 3 statements, manual FK assignment
        
        """
        session.execute(text(
            "INSERT INTO customers (name, email) VALUES (:name, :email)"
        ), {"name": "Jane Smith", "email": "jane@example.com"})
        
        # Need to get the ID...
        result = session.execute(text(
            "SELECT id FROM customers WHERE email = :email"
        ), {"email": "jane@example.com"})
        customer_id = result.scalar()
        
        # Now insert orders...
        session.execute(text(
            "INSERT INTO orders (customer_id, total) VALUES (:cid, :total)"
        ), {"cid": customer_id, "total": 199.99})
        
        session.commit()
        """
        print("   ⚠️  More code, manual FK management, error-prone")


def exercise_2_type_safety():
    """
    ORM provides type safety and IDE support
    """
    print("\n=== Exercise 2: Type Safety ===")
    
    # ORM: Type-safe
    print("\n1. ORM provides autocomplete and type checking:")
    customer = Customer(name="Test", email="test@example.com")
    # customer.name = 123  # IDE would warn about type mismatch
    # customer.invalid_field = "oops"  # IDE would catch this
    print("   ✅ IDE autocomplete works")
    print("   ✅ Type checkers catch errors")
    
    # Raw SQL: String-based (no type safety)
    print("\n2. Raw SQL is string-based:")
    query = "INSERT INTO customers (name, emil) VALUES (?, ?)"  # Typo: emil
    print(f"   Query: {query}")
    print("   ⚠️  No way to catch typos until runtime")
    print("   ⚠️  No autocomplete")
    print("   ⚠️  No type checking")


# ============================================================================
# EXERCISE 3: Performance - SQL Can Win
# ============================================================================

def exercise_3_bulk_operations():
    """
    Raw SQL is faster for bulk operations
    
    Compare performance:
    - Bulk inserts
    - Bulk updates
    - Complex aggregations
    """
    print("\n=== Exercise 3: Bulk Operations Performance ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    n = 1000
    
    # ORM: Bulk insert
    print(f"\n1. Inserting {n} customers...")
    
    with Session(engine) as session:
        start = time.time()
        
        # TODO: Insert 1000 customers using ORM
        for i in range(n):
            customer = Customer(name=f"Customer {i}", email=f"customer{i}@example.com")
            session.add(customer)
        session.commit()
        
        orm_time = time.time() - start
        print(f"   ORM time: {orm_time:.3f}s")
    
    # Raw SQL: Bulk insert
    with Session(engine) as session:
        # Clear table
        session.execute(text("DELETE FROM customers"))
        session.commit()
        
        start = time.time()
        
        # TODO: Insert 1000 customers using raw SQL
        # Hint: Use executemany() or batch insert
        customers_data = [
            {"name": f"Customer {i}", "email": f"customer{i}@example.com"}
            for i in range(n)
        ]
        session.execute(
            text("INSERT INTO customers (name, email) VALUES (:name, :email)"),
            customers_data
        )
        session.commit()
        
        sql_time = time.time() - start
        print(f"   Raw SQL time: {sql_time:.3f}s")
    
    print(f"\n   ⚡ Speedup: {orm_time/sql_time:.1f}x faster with raw SQL")
    print("   💡 For bulk operations, raw SQL wins!")


def exercise_4_complex_queries():
    """
    Complex analytical queries are often simpler in SQL
    """
    print("\n=== Exercise 4: Complex Queries ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create test data
    with Session(engine) as session:
        for i in range(10):
            customer = Customer(name=f"Customer {i}", email=f"c{i}@example.com")
            for j in range(3):
                order = Order(total=100 + i * 10)
                customer.orders.append(order)
            session.add(customer)
        session.commit()
    
    print("\n1. Get customers with total order value > 500:")
    
    # ORM Way (complex)
    print("\n   ORM Approach:")
    with Session(engine) as session:
        # TODO: Write this query using ORM
        # Hint: Use func.sum(), group_by(), having()
        from sqlalchemy import func
        
        result = session.query(
            Customer.name,
            func.sum(Order.total).label('total_orders')
        ).join(Customer.orders)\
         .group_by(Customer.id)\
         .having(func.sum(Order.total) > 500)\
         .all()
        
        for name, total in result:
            print(f"      {name}: ${total}")
    
    print("\n   Raw SQL Approach:")
    with Session(engine) as session:
        # TODO: Write the same query in raw SQL
        result = session.execute(text("""
            SELECT c.name, SUM(o.total) as total_orders
            FROM customers c
            JOIN orders o ON c.id = o.customer_id
            GROUP BY c.id
            HAVING SUM(o.total) > 500
        """))
        
        for row in result:
            print(f"      {row.name}: ${row.total_orders}")
    
    print("\n   💡 Raw SQL is often clearer for complex analytics!")


# ============================================================================
# EXERCISE 5: Database Portability - ORM Wins
# ============================================================================

def exercise_5_portability():
    """
    ORM provides database portability
    """
    print("\n=== Exercise 5: Database Portability ===")
    
    # ORM: Database agnostic
    print("\n1. ORM code works across databases:")
    print("   customer = Customer(name='Test')")
    print("   session.add(customer)")
    print("\n   ✅ Same code works on SQLite, PostgreSQL, MySQL, etc.")
    
    # Raw SQL: Database specific
    print("\n2. Raw SQL often database-specific:")
    print("\n   PostgreSQL:")
    print("   INSERT INTO customers (name) VALUES ('Test') RETURNING id;")
    print("\n   MySQL:")
    print("   INSERT INTO customers (name) VALUES ('Test'); SELECT LAST_INSERT_ID();")
    print("\n   SQLite:")
    print("   INSERT INTO customers (name) VALUES ('Test'); SELECT last_insert_rowid();")
    print("\n   ⚠️  Different syntax for each database!")


# ============================================================================
# EXERCISE 6: Abstraction Leakage - ORM Pitfall
# ============================================================================

def exercise_6_abstraction_leaks():
    """
    ORMs can leak abstractions and cause unexpected behavior
    
    Demonstrate:
    - N+1 query problem
    - Lazy loading surprises
    - Session lifecycle issues
    """
    print("\n=== Exercise 6: ORM Abstraction Leaks ===")
    
    engine = create_engine('sqlite:///:memory:', echo=True)
    Base.metadata.create_all(engine)
    
    # Create test data
    with Session(engine) as session:
        for i in range(5):
            customer = Customer(name=f"Customer {i}", email=f"c{i}@example.com")
            for j in range(3):
                order = Order(total=100)
                customer.orders.append(order)
            session.add(customer)
        session.commit()
    
    print("\n1. N+1 Query Problem:")
    print("   (Watch the SQL output below)")
    
    with Session(engine) as session:
        # TODO: Fetch customers and iterate orders
        customers = session.query(Customer).all()  # 1 query
        
        for customer in customers:
            print(f"{customer.name}: {len(customer.orders)} orders")  # N queries!
    
    print("\n   ⚠️  Generated 6 queries! (1 + 5)")
    print("   💡 This is unexpected for developers new to ORMs")


# ============================================================================
# EXERCISE 7: When to Use Each
# ============================================================================

def exercise_7_decision_guide():
    """
    Guidelines for choosing ORM vs raw SQL
    """
    print("\n=== Exercise 7: Decision Guide ===")
    
    print("\n🎯 Use ORM When:")
    print("   ✅ Building CRUD applications")
    print("   ✅ Working with object graphs and relationships")
    print("   ✅ Need database portability")
    print("   ✅ Developer productivity is priority")
    print("   ✅ Team is not SQL-expert")
    print("   ✅ Simple to moderate query complexity")
    
    print("\n🎯 Use Raw SQL When:")
    print("   ✅ Bulk operations (insert/update thousands of rows)")
    print("   ✅ Complex analytical queries")
    print("   ✅ Database-specific features (window functions, CTEs)")
    print("   ✅ Performance is critical")
    print("   ✅ Query optimization is easier in SQL")
    print("   ✅ Reporting and analytics")
    
    print("\n🎯 Hybrid Approach (Best!):")
    print("   ✅ Use ORM for 80% of application logic")
    print("   ✅ Use raw SQL for 20% of performance-critical queries")
    print("   ✅ SQLAlchemy makes this easy with text() and execute()")
    
    print("\n💡 Examples:")
    print("   • User registration: ORM (relationships, validation)")
    print("   • Daily sales report: Raw SQL (complex aggregation)")
    print("   • Product CRUD: ORM (simple, type-safe)")
    print("   • Bulk data import: Raw SQL (performance)")


# ============================================================================
# EXERCISE 8: Hybrid Approach
# ============================================================================

def exercise_8_hybrid_approach():
    """
    Use ORM and raw SQL together (best of both worlds)
    """
    print("\n=== Exercise 8: Hybrid Approach ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # Use ORM for regular operations
        print("\n1. Use ORM for CRUD:")
        customer = Customer(name="John Doe", email="john@example.com")
        session.add(customer)
        session.commit()
        print("   ✅ ORM: Simple and clean")
        
        # Use raw SQL for complex queries
        print("\n2. Use raw SQL for complex analytics:")
        result = session.execute(text("""
            SELECT 
                COUNT(*) as total_customers,
                SUM(order_count) as total_orders
            FROM (
                SELECT c.id, COUNT(o.id) as order_count
                FROM customers c
                LEFT JOIN orders o ON c.id = o.customer_id
                GROUP BY c.id
            )
        """))
        
        stats = result.first()
        print(f"   Total customers: {stats.total_customers}")
        print(f"   Total orders: {stats.total_orders}")
        print("   ✅ Raw SQL: Clear and performant")
        
        # Mix both!
        print("\n3. Mix both approaches:")
        # Find customers using raw SQL
        customer_ids = session.execute(text("""
            SELECT customer_id
            FROM orders
            GROUP BY customer_id
            HAVING SUM(total) > 1000
        """)).scalars().all()
        
        # Load full ORM objects for those IDs
        customers = session.query(Customer)\
            .filter(Customer.id.in_(customer_ids))\
            .all()
        
        print(f"   Found {len(customers)} high-value customers")
        print("   ✅ Best of both worlds!")


# ============================================================================
# REFLECTION QUESTIONS
# ============================================================================

REFLECTION_QUESTIONS = """
1. Why do ORMs exist if raw SQL is often faster?
   Hint: Think beyond performance

2. What is the "impedance mismatch" between OOP and SQL?
   Hint: Different paradigms

3. When would an ORM actually hurt performance?
   Hint: Think about what ORMs generate under the hood

4. How can you get ORM productivity with SQL performance?
   Hint: Hybrid approach

5. Is "ORM vs SQL" a false dichotomy?
   Hint: They complement each other

6. What role does developer skill play in this choice?
   Hint: SQL experts vs ORM experts
"""


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 3: ORM vs Raw SQL Trade-offs")
    print("=" * 60)
    
    exercise_1_productivity()
    exercise_2_type_safety()
    exercise_3_bulk_operations()
    exercise_4_complex_queries()
    exercise_5_portability()
    exercise_6_abstraction_leaks()
    exercise_7_decision_guide()
    exercise_8_hybrid_approach()
    
    print("\n" + "=" * 60)
    print("REFLECTION QUESTIONS")
    print("=" * 60)
    print(REFLECTION_QUESTIONS)
    
    print("\n💡 Key Takeaways:")
    print("   • ORMs prioritize productivity over performance")
    print("   • Raw SQL gives more control but less abstraction")
    print("   • Best approach: Use both strategically")
    print("   • Know when to use each")
    print("   • SQLAlchemy supports hybrid usage well")
    print("   • Don't be dogmatic - use the right tool!")

