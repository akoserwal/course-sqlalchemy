"""
Exercise 2: CRUD Operations with Core
Duration: 25 minutes
Difficulty: Medium

OBJECTIVE:
Master INSERT, SELECT, UPDATE, DELETE operations using SQLAlchemy Core's
SQL Expression Language.

SCENARIO:
Build a product inventory system with full CRUD capabilities.
"""

from sqlalchemy import (
    create_engine, MetaData, Table, Column,
    Integer, String, Float, DateTime, Boolean,
    select, insert, update, delete, func, and_, or_
)
from datetime import datetime

# Setup
engine = create_engine('sqlite:///inventory.db', echo=False)
metadata = MetaData()

# Define products table
products = Table(
    'products',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(100), nullable=False),
    Column('sku', String(20), unique=True, nullable=False),
    Column('price', Float, nullable=False),
    Column('stock', Integer, default=0),
    Column('category', String(50)),
    Column('is_active', Boolean, default=True),
    Column('created_at', DateTime, default=datetime.utcnow),
    Column('updated_at', DateTime, onupdate=datetime.utcnow)
)

metadata.create_all(engine)


def task1_insert_operations():
    """
    Task 1: INSERT operations
    
    Insert products using different methods:
    1. Single insert with values()
    2. Multiple inserts with execute_many
    3. Insert and get the generated ID
    """
    print("\n" + "=" * 60)
    print("Task 1: INSERT Operations")
    print("=" * 60)
    
    with engine.connect() as conn:
        # TODO: Insert a single product
        # stmt = insert(products).values(
        #     name='Laptop',
        #     sku='TECH-001',
        #     price=999.99,
        #     stock=10,
        #     category='Electronics'
        # )
        # result = conn.execute(stmt)
        # conn.commit()
        
        # TODO: Insert multiple products at once
        # data = [
        #     {'name': 'Mouse', 'sku': 'TECH-002', 'price': 25.99, 'stock': 50, 'category': 'Electronics'},
        #     {'name': 'Keyboard', 'sku': 'TECH-003', 'price': 75.50, 'stock': 30, 'category': 'Electronics'},
        #     # Add more products
        # ]
        # conn.execute(insert(products), data)
        # conn.commit()
        
        # TODO: Print the inserted product IDs
        
        pass


def task2_select_operations():
    """
    Task 2: SELECT operations
    
    Practice different types of queries:
    1. Select all columns
    2. Select specific columns
    3. WHERE clauses
    4. ORDER BY
    5. LIMIT and OFFSET
    """
    print("\n" + "=" * 60)
    print("Task 2: SELECT Operations")
    print("=" * 60)
    
    with engine.connect() as conn:
        # TODO: Select all products
        # stmt = select(products)
        # result = conn.execute(stmt)
        # for row in result:
        #     print(row.name, row.price)
        
        # TODO: Select only name and price
        # stmt = select(products.c.name, products.c.price)
        
        # TODO: WHERE: Products in Electronics category
        # stmt = select(products).where(products.c.category == 'Electronics')
        
        # TODO: WHERE: Products with price > 50 AND stock > 10
        # stmt = select(products).where(
        #     and_(products.c.price > 50, products.c.stock > 10)
        # )
        
        # TODO: WHERE with OR: Price < 30 OR price > 500
        # stmt = select(products).where(
        #     or_(products.c.price < 30, products.c.price > 500)
        # )
        
        # TODO: WHERE with IN: Category in ['Electronics', 'Books']
        # stmt = select(products).where(
        #     products.c.category.in_(['Electronics', 'Books'])
        # )
        
        # TODO: WHERE with LIKE: Name contains 'laptop' (case-insensitive)
        # stmt = select(products).where(products.c.name.ilike('%laptop%'))
        
        # TODO: ORDER BY price descending
        # stmt = select(products).order_by(desc(products.c.price))
        
        # TODO: LIMIT 5 products
        # stmt = select(products).limit(5)
        
        # TODO: Pagination: Skip 10, take 5
        # stmt = select(products).offset(10).limit(5)
        
        pass


def task3_update_operations():
    """
    Task 3: UPDATE operations
    
    Update product information:
    1. Update single product by ID
    2. Update multiple products with WHERE
    3. Update with calculations
    """
    print("\n" + "=" * 60)
    print("Task 3: UPDATE Operations")
    print("=" * 60)
    
    with engine.connect() as conn:
        # TODO: Update price of product with SKU 'TECH-001'
        # stmt = update(products)\
        #     .where(products.c.sku == 'TECH-001')\
        #     .values(price=899.99)
        # result = conn.execute(stmt)
        # conn.commit()
        # print(f"Updated {result.rowcount} rows")
        
        # TODO: Increase stock by 10 for all Electronics
        # stmt = update(products)\
        #     .where(products.c.category == 'Electronics')\
        #     .values(stock=products.c.stock + 10)
        
        # TODO: Apply 10% discount to products with stock > 50
        # stmt = update(products)\
        #     .where(products.c.stock > 50)\
        #     .values(price=products.c.price * 0.9)
        
        # TODO: Mark products as inactive if stock is 0
        # stmt = update(products)\
        #     .where(products.c.stock == 0)\
        #     .values(is_active=False)
        
        pass


def task4_delete_operations():
    """
    Task 4: DELETE operations
    
    Remove products from inventory:
    1. Delete by ID
    2. Delete with WHERE conditions
    3. Verify deletion
    """
    print("\n" + "=" * 60)
    print("Task 4: DELETE Operations")
    print("=" * 60)
    
    with engine.connect() as conn:
        # TODO: Delete product with SKU 'TECH-001'
        # stmt = delete(products).where(products.c.sku == 'TECH-001')
        # result = conn.execute(stmt)
        # conn.commit()
        # print(f"Deleted {result.rowcount} rows")
        
        # TODO: Delete all inactive products with 0 stock
        # stmt = delete(products).where(
        #     and_(products.c.is_active == False, products.c.stock == 0)
        # )
        
        # TODO: Verify deletion - count remaining products
        # count_stmt = select(func.count()).select_from(products)
        # result = conn.execute(count_stmt)
        # print(f"Remaining products: {result.scalar()}")
        
        pass


def task5_aggregation_queries():
    """
    Task 5: Aggregation queries
    
    Calculate statistics:
    1. Total products count
    2. Average price
    3. Total inventory value
    4. Products per category
    """
    print("\n" + "=" * 60)
    print("Task 5: Aggregation Queries")
    print("=" * 60)
    
    with engine.connect() as conn:
        # TODO: Count total products
        # stmt = select(func.count()).select_from(products)
        # total = conn.execute(stmt).scalar()
        # print(f"Total products: {total}")
        
        # TODO: Average price
        # stmt = select(func.avg(products.c.price))
        # avg_price = conn.execute(stmt).scalar()
        # print(f"Average price: ${avg_price:.2f}")
        
        # TODO: Total inventory value (sum of price * stock)
        # stmt = select(func.sum(products.c.price * products.c.stock))
        # total_value = conn.execute(stmt).scalar()
        # print(f"Total inventory value: ${total_value:.2f}")
        
        # TODO: Count products per category
        # stmt = select(
        #     products.c.category,
        #     func.count(products.c.id).label('count')
        # ).group_by(products.c.category)
        # result = conn.execute(stmt)
        # for row in result:
        #     print(f"{row.category}: {row.count} products")
        
        # TODO: Average price per category (only categories with avg > 100)
        # stmt = select(
        #     products.c.category,
        #     func.avg(products.c.price).label('avg_price')
        # ).group_by(products.c.category)\
        #  .having(func.avg(products.c.price) > 100)
        
        pass


def main():
    print("=" * 60)
    print("Exercise 2: CRUD Operations with Core")
    print("=" * 60)
    
    task1_insert_operations()
    task2_select_operations()
    task3_update_operations()
    task4_delete_operations()
    task5_aggregation_queries()


if __name__ == "__main__":
    main()

