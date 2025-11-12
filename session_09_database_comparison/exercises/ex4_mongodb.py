"""
Exercise 4: MongoDB Integration and Comparison
Duration: 20 minutes
Difficulty: Medium

OBJECTIVE:
Understand how MongoDB differs from SQL databases.
Compare document-based vs relational storage.

INSTALLATION:
pip install pymongo
# Or use Docker: docker run -p 27017:27017 mongo

NOTE: This exercise demonstrates the differences.
SQLAlchemy is NOT used with MongoDB (different paradigm).
"""

try:
    from pymongo import MongoClient
    from pymongo.errors import PyMongoError
    PYMONGO_AVAILABLE = True
except ImportError:
    PYMONGO_AVAILABLE = False
    print("⚠️  PyMongo not installed. Install with: pip install pymongo")

from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, Session
from datetime import datetime
import json

Base = declarative_base()

# SQL Models (SQLAlchemy)
class SQLUser(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    email = Column(String(100))
    
    orders = relationship('SQLOrder', back_populates='user')

class SQLOrder(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    total = Column(Float)
    
    user = relationship('SQLUser', back_populates='orders')


def demo_sql_approach():
    """
    Demonstrate SQL approach with SQLAlchemy
    """
    print("\n" + "=" * 60)
    print("SQL Approach (PostgreSQL/MySQL/SQLite)")
    print("=" * 60)
    
    engine = create_engine('sqlite:///mongo_comparison.db', echo=False)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # Create user and orders (separate tables, relationships)
        user = SQLUser(name='Alice', email='alice@example.com')
        order1 = SQLOrder(total=100.0, user=user)
        order2 = SQLOrder(total=200.0, user=user)
        
        session.add_all([user, order1, order2])
        session.commit()
        
        print("\n✅ Created user with orders in SQL")
        print("\nData structure:")
        print("  users table:")
        print(f"    - id: {user.id}, name: {user.name}")
        print("  orders table:")
        for order in user.orders:
            print(f"    - id: {order.id}, user_id: {order.user_id}, total: {order.total}")
        
        # Query requires JOIN
        print("\n📊 To get user with orders, SQL uses JOIN:")
        print("  SELECT users.*, orders.* FROM users")
        print("  LEFT JOIN orders ON users.id = orders.user_id")


def demo_mongodb_approach():
    """
    Demonstrate MongoDB approach
    """
    if not PYMONGO_AVAILABLE:
        return
    
    print("\n" + "=" * 60)
    print("MongoDB Approach (Document Database)")
    print("=" * 60)
    
    try:
        # Connect to MongoDB
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=2000)
        # Test connection
        client.server_info()
        
        db = client.comparison_demo
        users_collection = db.users
        
        # Clear collection
        users_collection.delete_many({})
        
        # Create user with embedded orders (single document!)
        user_doc = {
            'name': 'Alice',
            'email': 'alice@example.com',
            'orders': [  # Embedded documents
                {'id': 1, 'total': 100.0, 'date': datetime.utcnow()},
                {'id': 2, 'total': 200.0, 'date': datetime.utcnow()}
            ],
            'created_at': datetime.utcnow()
        }
        
        result = users_collection.insert_one(user_doc)
        print(f"\n✅ Created user document in MongoDB")
        
        # Retrieve
        retrieved = users_collection.find_one({'_id': result.inserted_id})
        
        print("\nData structure (single document):")
        print(json.dumps({
            'name': retrieved['name'],
            'email': retrieved['email'],
            'orders': retrieved['orders']
        }, indent=2, default=str))
        
        print("\n📊 No JOIN needed - everything in one document!")
        
        client.close()
        
    except PyMongoError as e:
        print(f"\n⚠️  MongoDB not available: {e}")
        print("   Install MongoDB or use Docker:")
        print("   docker run -p 27017:27017 mongo")


def demo_mongodb_transactions():
    """
    Demonstrate MongoDB transactions (4.0+)
    """
    if not PYMONGO_AVAILABLE:
        return
    
    print("\n" + "=" * 60)
    print("MongoDB Transactions (Version 4.0+)")
    print("=" * 60)
    
    try:
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=2000)
        client.server_info()
        
        db = client.banking_demo
        accounts = db.accounts
        
        # Clear collection
        accounts.delete_many({})
        
        # Create accounts
        accounts.insert_many([
            {'_id': 1, 'name': 'Alice', 'balance': 1000},
            {'_id': 2, 'name': 'Bob', 'balance': 500}
        ])
        
        print("\nInitial balances:")
        for acc in accounts.find():
            print(f"  {acc['name']}: ${acc['balance']}")
        
        # Perform atomic transfer using transaction
        print("\n💰 Transferring $100 from Alice to Bob (with transaction)...")
        
        with client.start_session() as session:
            with session.start_transaction():
                # Deduct from Alice
                accounts.update_one(
                    {'_id': 1},
                    {'$inc': {'balance': -100}},
                    session=session
                )
                
                # Add to Bob
                accounts.update_one(
                    {'_id': 2},
                    {'$inc': {'balance': 100}},
                    session=session
                )
                
                # Transaction commits here
        
        print("Final balances:")
        for acc in accounts.find():
            print(f"  {acc['name']}: ${acc['balance']}")
        
        print("\n✅ MongoDB: Atomic transaction successful!")
        
        client.close()
        
    except PyMongoError as e:
        print(f"\n⚠️  MongoDB transactions not available: {e}")
        print("   Requires MongoDB 4.0+ with replica set")


def comparison_summary():
    """
    Summary of SQL vs MongoDB
    """
    print("\n" + "=" * 60)
    print("SQL vs MongoDB Comparison")
    print("=" * 60)
    
    print("""
┌────────────────────────────────────────────────────────────┐
│                     Key Differences                        │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  SQL (PostgreSQL)         │  MongoDB                       │
│  ────────────────         │  ───────                       │
│                           │                                │
│  Tables & Rows            │  Collections & Documents       │
│  Fixed Schema             │  Flexible Schema               │
│  Relationships (JOINs)    │  Embedded or Referenced        │
│  Strong ACID (always)     │  ACID (4.0+, optional)         │
│  Vertical Scaling         │  Horizontal Scaling            │
│  Normalized Data          │  Denormalized Data             │
│  SQL Language             │  JSON-like Queries             │
│                           │                                │
└────────────────────────────────────────────────────────────┘

When to use SQL:
────────────────
✅ Complex relationships
✅ Strong ACID requirements
✅ Well-defined schema
✅ Complex queries with JOINs
✅ Financial systems
✅ E-commerce platforms

When to use MongoDB:
───────────────────
✅ Flexible/evolving schema
✅ Document-centric data
✅ Horizontal scaling needs
✅ Rapid development
✅ Content management
✅ Real-time applications

Hybrid Approach:
───────────────
Use BOTH! PostgreSQL for transactions, MongoDB for flexible content.
    """)


def main():
    print("=" * 60)
    print("Exercise 4: MongoDB Integration and Comparison")
    print("=" * 60)
    
    demo_sql_approach()
    demo_mongodb_approach()
    demo_mongodb_transactions()
    comparison_summary()
    
    print("\n" + "=" * 60)
    print("✅ Exercise Complete!")
    print("=" * 60)
    print("\n💡 Key Takeaway:")
    print("   SQL and NoSQL solve different problems.")
    print("   Choose based on your use case, not trends!")


if __name__ == "__main__":
    main()


# REFLECTION QUESTIONS:
#
# Q1: What's the main difference between SQL tables and MongoDB collections?
# A:
#
# Q2: When would you embed documents vs use references in MongoDB?
# A:
#
# Q3: How does MongoDB's transaction support compare to PostgreSQL?
# A:
#
# Q4: For an e-commerce site, would you choose SQL or MongoDB? Why?
# A:

