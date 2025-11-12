"""
Exercise 2: Active Record vs Data Mapper Patterns

Compare and implement two fundamental ORM patterns:
- Active Record: Domain objects know how to persist themselves
- Data Mapper: Separate mapper handles persistence
"""

from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, Session
from abc import ABC, abstractmethod

Base = declarative_base()


# ============================================================================
# PATTERN 1: ACTIVE RECORD (Django ORM style)
# ============================================================================

class ActiveRecordBase:
    """
    Base class providing Active Record capabilities
    
    In Active Record pattern:
    - Objects know how to save/update/delete themselves
    - Business logic and persistence are mixed
    - Convenient but couples domain to database
    """
    
    _session = None
    
    @classmethod
    def set_session(cls, session):
        """Set the session for all Active Record objects"""
        cls._session = session
    
    def save(self):
        """Save this object to database"""
        # TODO: Implement save
        # Hint: Use self._session.add() and commit()
        pass
    
    def delete(self):
        """Delete this object from database"""
        # TODO: Implement delete
        pass
    
    @classmethod
    def find_by_id(cls, id):
        """Find object by ID"""
        # TODO: Implement find
        pass
    
    @classmethod
    def find_all(cls):
        """Find all objects of this type"""
        # TODO: Implement find_all
        pass


class Product(Base, ActiveRecordBase):
    """Product using Active Record pattern"""
    __tablename__ = 'products_ar'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    price = Column(Float)
    stock = Column(Integer)
    
    def __init__(self, name, price, stock=0):
        self.name = name
        self.price = price
        self.stock = stock
    
    # Business logic mixed with domain object
    def apply_discount(self, percentage):
        """Apply discount to product"""
        self.price = self.price * (1 - percentage / 100)
        return self
    
    def restock(self, quantity):
        """Add stock"""
        self.stock += quantity
        return self
    
    def is_in_stock(self):
        """Check if product is available"""
        return self.stock > 0


# ============================================================================
# PATTERN 2: DATA MAPPER (SQLAlchemy default style)
# ============================================================================

class ProductDM(Base):
    """Product using Data Mapper pattern (plain domain object)"""
    __tablename__ = 'products_dm'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    price = Column(Float)
    stock = Column(Integer)
    
    def __init__(self, name, price, stock=0):
        self.name = name
        self.price = price
        self.stock = stock
    
    # Pure business logic, no persistence code
    def apply_discount(self, percentage):
        """Apply discount to product"""
        self.price = self.price * (1 - percentage / 100)
        return self
    
    def restock(self, quantity):
        """Add stock"""
        self.stock += quantity
        return self
    
    def is_in_stock(self):
        """Check if product is available"""
        return self.stock > 0


class ProductRepository:
    """
    Data Mapper: Separate class handles persistence
    
    Benefits:
    - Domain objects are database-agnostic
    - Easy to test (mock the repository)
    - Flexible (swap implementations)
    """
    
    def __init__(self, session: Session):
        self.session = session
    
    def save(self, product: ProductDM):
        """Persist product"""
        # TODO: Implement save
        pass
    
    def delete(self, product: ProductDM):
        """Delete product"""
        # TODO: Implement delete
        pass
    
    def find_by_id(self, product_id: int):
        """Find product by ID"""
        # TODO: Implement find
        pass
    
    def find_all(self):
        """Find all products"""
        # TODO: Implement find_all
        pass
    
    def find_by_name(self, name: str):
        """Find products by name"""
        # TODO: Implement find by name
        pass
    
    def find_in_stock(self):
        """Find products that are in stock"""
        # TODO: Implement custom query
        pass


# ============================================================================
# COMPARISON EXERCISES
# ============================================================================

def exercise_1_active_record_usage():
    """
    Use Active Record pattern
    
    Tasks:
    1. Complete ActiveRecordBase methods
    2. Create products and save them
    3. Find products
    4. Update and delete products
    5. Notice how domain object handles persistence
    """
    print("\n=== Exercise 1: Active Record Usage ===")
    
    engine = create_engine('sqlite:///:memory:', echo=True)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # Set session for Active Record
        ActiveRecordBase.set_session(session)
        
        # TODO: Create a product
        # product = Product("Laptop", 999.99, stock=10)
        # product.save()
        
        # TODO: Apply discount and save
        # product.apply_discount(10)
        # product.save()
        
        # TODO: Find product
        # found = Product.find_by_id(product.id)
        # print(f"Found: {found.name} - ${found.price}")
        
        # TODO: Delete product
        # found.delete()
        
        pass


def exercise_2_data_mapper_usage():
    """
    Use Data Mapper pattern
    
    Tasks:
    1. Complete ProductRepository methods
    2. Create products via repository
    3. Find products via repository
    4. Update products (business logic) then save via repository
    5. Notice separation of concerns
    """
    print("\n=== Exercise 2: Data Mapper Usage ===")
    
    engine = create_engine('sqlite:///:memory:', echo=True)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        repo = ProductRepository(session)
        
        # TODO: Create a product
        # product = ProductDM("Laptop", 999.99, stock=10)
        # repo.save(product)
        
        # TODO: Apply discount (business logic only)
        # product.apply_discount(10)
        # repo.save(product)  # Explicit save via repository
        
        # TODO: Find product
        # found = repo.find_by_id(product.id)
        # print(f"Found: {found.name} - ${found.price}")
        
        # TODO: Use custom query
        # in_stock = repo.find_in_stock()
        # print(f"Products in stock: {len(in_stock)}")
        
        pass


def exercise_3_testability_comparison():
    """
    Compare testability of both patterns
    
    Tasks:
    1. Try to unit test Product.apply_discount() (Active Record)
       - Notice it's hard to test without database
    2. Try to unit test ProductDM.apply_discount() (Data Mapper)
       - Notice it's easy - no database needed!
    3. Mock ProductRepository for testing
    """
    print("\n=== Exercise 3: Testability Comparison ===")
    
    # Unit test for Data Mapper (easy!)
    print("\n1. Testing Data Mapper (no database needed):")
    product_dm = ProductDM("Test Product", 100.0, stock=5)
    product_dm.apply_discount(20)
    assert product_dm.price == 80.0, "Discount not applied correctly"
    print("   ✅ Data Mapper: Easy to test without database")
    
    # Unit test for Active Record (harder!)
    print("\n2. Testing Active Record (needs database!):")
    # TODO: Try to test Product.apply_discount()
    # You'll need to set up a session first!
    print("   ⚠️  Active Record: Harder to test, needs database setup")
    
    # Mocking Data Mapper
    print("\n3. Mocking is easier with Data Mapper:")
    
    class MockProductRepository:
        def __init__(self):
            self.products = {}
            self.next_id = 1
        
        def save(self, product):
            if not product.id:
                product.id = self.next_id
                self.next_id += 1
            self.products[product.id] = product
        
        def find_by_id(self, product_id):
            return self.products.get(product_id)
    
    # TODO: Use MockProductRepository in a test
    # No database needed at all!
    pass


def exercise_4_flexibility_comparison():
    """
    Compare flexibility of patterns
    
    Tasks:
    1. Add caching to ProductRepository (Data Mapper)
    2. Add validation to ProductRepository
    3. Try to add these to Active Record (harder!)
    4. Implement ProductRepository that uses Redis instead
    """
    print("\n=== Exercise 4: Flexibility Comparison ===")
    
    # Data Mapper: Easy to add caching
    class CachedProductRepository(ProductRepository):
        def __init__(self, session):
            super().__init__(session)
            self.cache = {}
        
        def find_by_id(self, product_id: int):
            if product_id in self.cache:
                print(f"   💾 Cache hit for product {product_id}")
                return self.cache[product_id]
            
            product = super().find_by_id(product_id)
            if product:
                self.cache[product_id] = product
            return product
    
    # TODO: Test caching
    # engine = create_engine('sqlite:///:memory:')
    # Base.metadata.create_all(engine)
    # with Session(engine) as session:
    #     repo = CachedProductRepository(session)
    #     # First call: database
    #     # Second call: cache
    
    print("   ✅ Data Mapper: Easy to extend behavior")
    print("   ⚠️  Active Record: Harder to extend without modifying class")


def exercise_5_choose_pattern():
    """
    Decide which pattern to use
    
    Tasks:
    1. List pros and cons of each pattern
    2. Identify scenarios for Active Record
    3. Identify scenarios for Data Mapper
    4. Implement a hybrid approach
    """
    print("\n=== Exercise 5: Choosing the Right Pattern ===")
    
    print("\n📊 Active Record:")
    print("   Pros:")
    print("      • Simple and intuitive")
    print("      • Less code for simple CRUD")
    print("      • Good for rapid prototyping")
    print("   Cons:")
    print("      • Couples domain to database")
    print("      • Harder to test")
    print("      • Less flexible")
    
    print("\n📊 Data Mapper:")
    print("   Pros:")
    print("      • Separation of concerns")
    print("      • Easy to test")
    print("      • Flexible and extensible")
    print("   Cons:")
    print("      • More code")
    print("      • More abstraction")
    print("      • Steeper learning curve")
    
    print("\n🎯 Use Active Record when:")
    print("      • Building simple CRUD apps")
    print("      • Rapid prototyping")
    print("      • Database structure mirrors domain closely")
    
    print("\n🎯 Use Data Mapper when:")
    print("      • Complex domain logic")
    print("      • Need testability")
    print("      • Domain should be database-agnostic")
    print("      • Building large applications")
    
    # TODO: Implement a hybrid approach
    # Hint: SQLAlchemy allows both patterns!
    pass


# ============================================================================
# ADVANCED: REPOSITORY PATTERN
# ============================================================================

class Repository(ABC):
    """Abstract repository interface"""
    
    @abstractmethod
    def add(self, entity):
        pass
    
    @abstractmethod
    def remove(self, entity):
        pass
    
    @abstractmethod
    def find_by_id(self, entity_id):
        pass
    
    @abstractmethod
    def find_all(self):
        pass


class SQLAlchemyProductRepository(Repository):
    """Concrete repository using SQLAlchemy"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def add(self, product: ProductDM):
        self.session.add(product)
        self.session.commit()
    
    def remove(self, product: ProductDM):
        self.session.delete(product)
        self.session.commit()
    
    def find_by_id(self, product_id: int):
        return self.session.get(ProductDM, product_id)
    
    def find_all(self):
        return self.session.query(ProductDM).all()


# TODO: Implement an InMemoryProductRepository for testing
class InMemoryProductRepository(Repository):
    """Repository using in-memory dictionary (for testing)"""
    
    def __init__(self):
        self.products = {}
        self.next_id = 1
    
    def add(self, product: ProductDM):
        # TODO: Implement
        pass
    
    def remove(self, product: ProductDM):
        # TODO: Implement
        pass
    
    def find_by_id(self, product_id: int):
        # TODO: Implement
        pass
    
    def find_all(self):
        # TODO: Implement
        pass


# ============================================================================
# REFLECTION QUESTIONS
# ============================================================================

REFLECTION_QUESTIONS = """
1. Which pattern is more "Pythonic"? Why?

2. How does SQLAlchemy's Session relate to the Repository pattern?

3. When would you use Active Record in a large application?

4. How can you achieve the benefits of both patterns?
   Hint: Think about layered architecture

5. What is the relationship between Data Mapper and Domain-Driven Design?

6. How would you implement a repository that works with multiple databases?
"""


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 2: Active Record vs Data Mapper Patterns")
    print("=" * 60)
    
    exercise_1_active_record_usage()
    exercise_2_data_mapper_usage()
    exercise_3_testability_comparison()
    exercise_4_flexibility_comparison()
    exercise_5_choose_pattern()
    
    print("\n" + "=" * 60)
    print("REFLECTION QUESTIONS")
    print("=" * 60)
    print(REFLECTION_QUESTIONS)
    
    print("\n💡 Key Takeaways:")
    print("   • Active Record: Convenient but coupled")
    print("   • Data Mapper: More code but more flexible")
    print("   • SQLAlchemy supports both patterns")
    print("   • Choose based on application complexity")
    print("   • Repository pattern adds another abstraction layer")

