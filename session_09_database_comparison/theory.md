# Session 9: Theory - Database Comparison

## Introduction

Not all databases are created equal. Understanding the differences in ACID support, ORM compatibility, and use cases will help you choose the right database for your application.

---

## 1. Database Taxonomy

```
┌──────────────────────────────────────────────────────────┐
│                    Database Universe                     │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  RELATIONAL (SQL)          │    NoSQL                    │
│  ──────────────            │    ─────                    │
│                            │                             │
│  • PostgreSQL              │    • MongoDB (Document)     │
│  • MySQL                   │    • Redis (Key-Value)      │
│  • SQLite                  │    • Cassandra (Column)     │
│  • Oracle                  │    • Neo4j (Graph)          │
│  • SQL Server              │    • DynamoDB (Key-Value)   │
│                            │                             │
│  Strong ACID ✅            │    Varied ACID Support ⚠️   │
│  Schema Required ✅        │    Schema Flexible ✅        │
│  Joins Native ✅           │    Joins Limited ❌          │
│  Vertical Scaling          │    Horizontal Scaling ✅     │
│                            │                             │
└──────────────────────────────────────────────────────────┘
```

---

## 2. ACID Support in Relational Databases

### PostgreSQL (Excellent ACID Support)

```
┌──────────────────────────────────────────────────────────┐
│                      PostgreSQL                          │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Atomicity      ✅ Full support with WAL                 │
│  Consistency    ✅ Strong constraints + triggers         │
│  Isolation      ✅ All levels (default: READ COMMITTED)  │
│  Durability     ✅ MVCC + WAL + fsync                    │
│                                                          │
│  Additional Features:                                    │
│  • MVCC (Multi-Version Concurrency Control)             │
│  • Advanced isolation (SERIALIZABLE with SSI)           │
│  • Savepoints                                            │
│  • Two-phase commit                                      │
│  • Foreign data wrappers                                 │
│                                                          │
│  Best For: Complex queries, data integrity, ACID        │
└──────────────────────────────────────────────────────────┘
```

**Example:**
```python
from sqlalchemy import create_engine

# PostgreSQL with full ACID
engine = create_engine(
    'postgresql://user:pass@localhost/mydb',
    isolation_level='SERIALIZABLE'  # Strongest isolation
)

# Concurrent transactions work perfectly
with engine.begin() as conn:
    # Transaction is fully isolated
    conn.execute(text("UPDATE accounts SET balance = balance - 100 WHERE id = 1"))
    conn.execute(text("UPDATE accounts SET balance = balance + 100 WHERE id = 2"))
    # Both or neither - guaranteed!
```

### MySQL/MariaDB (Good ACID Support with InnoDB)

```
┌──────────────────────────────────────────────────────────┐
│                     MySQL (InnoDB)                       │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Atomicity      ✅ With InnoDB engine                    │
│  Consistency    ✅ Foreign keys, constraints             │
│  Isolation      ✅ All levels (default: REPEATABLE READ) │
│  Durability     ✅ WAL (redo logs)                       │
│                                                          │
│  ⚠️  Important: MyISAM engine does NOT support ACID!    │
│                                                          │
│  Best For: Web applications, read-heavy workloads       │
└──────────────────────────────────────────────────────────┘
```

**Example:**
```python
# MySQL with InnoDB
engine = create_engine(
    'mysql+pymysql://user:pass@localhost/mydb',
    isolation_level='REPEATABLE READ'
)

# Ensure InnoDB engine
with engine.begin() as conn:
    conn.execute(text("""
        CREATE TABLE accounts (
            id INT PRIMARY KEY,
            balance DECIMAL(10,2)
        ) ENGINE=InnoDB  -- Critical for ACID!
    """))
```

### SQLite (Limited but Useful ACID)

```
┌──────────────────────────────────────────────────────────┐
│                        SQLite                            │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Atomicity      ✅ Journaling modes                      │
│  Consistency    ✅ Constraints, triggers                 │
│  Isolation      ⚠️  SERIALIZABLE only (locks database)   │
│  Durability     ✅ WAL mode                              │
│                                                          │
│  Limitations:                                            │
│  • Single writer at a time                               │
│  • Database-level locking                                │
│  • Not for high-concurrency                              │
│                                                          │
│  Best For: Development, testing, embedded systems       │
└──────────────────────────────────────────────────────────┘
```

**Example:**
```python
# SQLite with WAL mode for better concurrency
engine = create_engine(
    'sqlite:///mydb.db',
    connect_args={'timeout': 10}  # Wait for locks
)

# Enable WAL mode
with engine.connect() as conn:
    conn.execute(text("PRAGMA journal_mode=WAL"))
    
# Concurrent reads OK, but only one writer
```

---

## 3. ACID in NoSQL Databases

### MongoDB (Eventual ACID)

```
┌──────────────────────────────────────────────────────────┐
│                       MongoDB                            │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Version 4.0+: Multi-Document ACID Transactions ✅       │
│  Version < 4.0: Single document atomicity only           │
│                                                          │
│  Atomicity      ✅ Multi-doc transactions (4.0+)         │
│  Consistency    ⚠️  Eventually consistent by default     │
│  Isolation      ⚠️  Snapshot isolation                   │
│  Durability     ✅ Journaling + Write concern            │
│                                                          │
│  Trade-off: Speed & Flexibility vs Strong Consistency   │
│                                                          │
│  Best For: Flexible schemas, horizontal scaling         │
└──────────────────────────────────────────────────────────┘
```

**Example:**
```python
from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client.mydb

# Multi-document transaction (MongoDB 4.0+)
with client.start_session() as session:
    with session.start_transaction():
        # Atomic across multiple documents
        db.accounts.update_one(
            {'_id': 1},
            {'$inc': {'balance': -100}},
            session=session
        )
        db.accounts.update_one(
            {'_id': 2},
            {'$inc': {'balance': 100}},
            session=session
        )
        # Both or neither!
```

**Comparison with SQL:**
```
SQL (PostgreSQL):
─────────────────
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;

MongoDB:
────────
session.start_transaction()
db.accounts.update_one({'_id': 1}, {'$inc': {'balance': -100}}, session=s)
db.accounts.update_one({'_id': 2}, {'$inc': {'balance': 100}}, session=s)
session.commit_transaction()

Key Difference: SQL has decades of ACID maturity
                MongoDB added it recently (trade-offs)
```

### Redis (Limited ACID)

```
┌──────────────────────────────────────────────────────────┐
│                         Redis                            │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Atomicity      ✅ Single command, transactions w/MULTI  │
│  Consistency    ⚠️  No constraints or validation         │
│  Isolation      ✅ Single-threaded execution             │
│  Durability     ⚠️  Optional (RDB/AOF persistence)       │
│                                                          │
│  Trade-off: Extreme speed vs Data guarantees            │
│                                                          │
│  Best For: Caching, real-time, pub/sub                  │
└──────────────────────────────────────────────────────────┘
```

**Example:**
```python
import redis

r = redis.Redis(host='localhost', port=6379)

# Atomic operation with MULTI/EXEC (like transactions)
pipe = r.pipeline()
pipe.decrby('account:1:balance', 100)
pipe.incrby('account:2:balance', 100)
pipe.execute()  # Atomic execution

# But: No rollback if business logic fails!
```

### Cassandra (Tunable Consistency)

```
┌──────────────────────────────────────────────────────────┐
│                       Cassandra                          │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Atomicity      ⚠️  Row-level only                       │
│  Consistency    ⚠️  Tunable (AP from CAP theorem)        │
│  Isolation      ❌ No multi-row isolation                │
│  Durability     ✅ Replication                           │
│                                                          │
│  Philosophy: Availability over Consistency (BASE)       │
│                                                          │
│  Best For: Time-series, IoT, distributed systems        │
└──────────────────────────────────────────────────────────┘
```

---

## 4. SQLAlchemy Database Support

### Compatibility Matrix

```
┌──────────────────────────────────────────────────────────────┐
│          SQLAlchemy Database Support                         │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Database      │ Support │ Driver        │ ACID  │ Features │
│  ─────────────┼─────────┼───────────────┼───────┼──────────│
│  PostgreSQL   │ ⭐⭐⭐⭐⭐ │ psycopg2      │ ✅✅✅  │ All      │
│  MySQL        │ ⭐⭐⭐⭐  │ pymysql       │ ✅✅✅  │ Most     │
│  SQLite       │ ⭐⭐⭐⭐  │ built-in      │ ✅✅   │ Basic    │
│  Oracle       │ ⭐⭐⭐⭐  │ cx_Oracle     │ ✅✅✅  │ All      │
│  SQL Server   │ ⭐⭐⭐⭐  │ pyodbc        │ ✅✅✅  │ All      │
│  ─────────────┼─────────┼───────────────┼───────┼──────────│
│  MongoDB      │ ❌      │ N/A           │ ⚠️    │ Use PyMongo│
│  Redis        │ ❌      │ N/A           │ ⚠️    │ Use redis-py│
│  Cassandra    │ ❌      │ N/A           │ ❌    │ Use cql   │
│                                                              │
└──────────────────────────────────────────────────────────────┘

Note: SQLAlchemy is designed for SQL databases.
      For NoSQL, use native drivers.
```

### Database-Specific Features in SQLAlchemy

**PostgreSQL:**
```python
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY

class User(Base):
    __tablename__ = 'users'
    
    id = Column(UUID(as_uuid=True), primary_key=True)
    data = Column(JSONB)  # PostgreSQL JSON with indexing
    tags = Column(ARRAY(String))  # Native array support
    
# PostgreSQL-specific features
from sqlalchemy.dialects.postgresql import insert

stmt = insert(users).values(name='Alice')
stmt = stmt.on_conflict_do_update(
    index_elements=['email'],
    set_={'name': stmt.excluded.name}
)
# UPSERT (INSERT ... ON CONFLICT UPDATE)
```

**MySQL:**
```python
# MySQL-specific hint
from sqlalchemy import select

stmt = select(users).prefix_with('SQL_NO_CACHE')
# MySQL query cache control

# MySQL REPLACE (delete + insert)
from sqlalchemy.dialects.mysql import insert
stmt = insert(users).values(id=1, name='Alice')
stmt = stmt.prefix_with('REPLACE')
```

**SQLite:**
```python
# SQLite pragmas
with engine.connect() as conn:
    conn.execute(text("PRAGMA foreign_keys=ON"))
    conn.execute(text("PRAGMA journal_mode=WAL"))
    conn.execute(text("PRAGMA synchronous=NORMAL"))
```

---

## 5. Performance Comparison

```
Benchmark: 10,000 INSERT operations

┌──────────────────────────────────────────────────────────┐
│                  Transaction Speed                       │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Redis (in-memory)     ████████████████████  1,000 ms   │
│  SQLite (WAL)          ███████████████       3,000 ms   │
│  PostgreSQL            █████████████          2,800 ms   │
│  MySQL (InnoDB)        ████████████          2,500 ms   │
│  MongoDB               ██████████████        3,200 ms   │
│                                                          │
│  * With transactions/durability enabled                  │
│  * Single machine, default config                        │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│                Concurrent Read Performance               │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Redis                 ████████████████████  100,000/s   │
│  PostgreSQL (MVCC)     ██████████████        50,000/s    │
│  MySQL (MVCC)          ████████████          40,000/s    │
│  MongoDB               ███████████████        55,000/s    │
│  SQLite (locked)       ██                     5,000/s    │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 6. CAP Theorem and Trade-offs

```
┌──────────────────────────────────────────────────────────┐
│                     CAP Theorem                          │
│                                                          │
│         Choose TWO of THREE:                             │
│                                                          │
│            ┌─────────────┐                               │
│            │ Consistency │                               │
│            └──────┬──────┘                               │
│                   │                                      │
│         ┌─────────┼─────────┐                            │
│         │                   │                            │
│  ┌──────▼──────┐    ┌──────▼──────┐                     │
│  │Availability │    │  Partition  │                      │
│  │             │    │  Tolerance  │                      │
│  └─────────────┘    └─────────────┘                     │
│                                                          │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  CA (Consistency + Availability)                         │
│  • PostgreSQL, MySQL, Oracle                             │
│  • Works until network partition                         │
│  • Traditional RDBMS choice                              │
│                                                          │
│  CP (Consistency + Partition Tolerance)                  │
│  • MongoDB (strong consistency mode)                     │
│  • HBase, Redis (cluster)                                │
│  • May become unavailable                                │
│                                                          │
│  AP (Availability + Partition Tolerance)                 │
│  • Cassandra, DynamoDB, Riak                             │
│  • Always available                                      │
│  • Eventually consistent                                 │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 7. Choosing the Right Database

### Decision Matrix

```
┌──────────────────────────────────────────────────────────────┐
│                    Use Case → Database                       │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Financial System        → PostgreSQL                        │
│  • Strong ACID required  • Full consistency                  │
│  • Complex transactions  • Foreign keys                      │
│                                                              │
│  E-commerce Platform     → PostgreSQL or MySQL               │
│  • Product catalog       • Relationships                     │
│  • Order management      • Moderate complexity               │
│                                                              │
│  Content Management      → PostgreSQL or MongoDB             │
│  • Flexible schemas      • Document storage                  │
│  • Full-text search      • JSON data                         │
│                                                              │
│  Real-Time Analytics     → Cassandra or DynamoDB             │
│  • Time-series data      • High write throughput             │
│  • Distributed           • Eventually consistent OK          │
│                                                              │
│  Caching Layer           → Redis                             │
│  • Key-value store       • In-memory speed                   │
│  • Session storage       • Pub/sub                           │
│                                                              │
│  Mobile Backend          → MongoDB or DynamoDB               │
│  • Flexible schemas      • Global distribution               │
│  • Offline sync          • Horizontal scaling                │
│                                                              │
│  Development/Prototyping → SQLite                            │
│  • No setup required     • File-based                        │
│  • Full SQL support      • Easy deployment                   │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 8. Migration Strategies

### SQL → SQL (Easy)

```python
# Same code, different connection string!

# Development (SQLite)
dev_engine = create_engine('sqlite:///dev.db')

# Staging (PostgreSQL)
staging_engine = create_engine('postgresql://localhost/staging')

# Production (PostgreSQL with replicas)
prod_engine = create_engine('postgresql://prod-master/db')

# Models work identically!
Base.metadata.create_all(dev_engine)
Base.metadata.create_all(staging_engine)
Base.metadata.create_all(prod_engine)
```

### SQL → NoSQL (Complex)

```python
# SQL Model
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String)
    
    orders = relationship('Order')

# MongoDB Equivalent (PyMongo)
user_doc = {
    '_id': 1,
    'name': 'Alice',
    'email': 'alice@example.com',
    'orders': [  # Embedded documents
        {'id': 1, 'total': 100},
        {'id': 2, 'total': 200}
    ]
}
db.users.insert_one(user_doc)

# Key Differences:
# • No automatic relationships
# • Embedded vs referenced documents
# • No joins (denormalize data)
# • Different query syntax
```

---

## 9. Real-World Hybrid Architectures

```
┌──────────────────────────────────────────────────────────┐
│            Modern Application Architecture               │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  ┌─────────────┐                                         │
│  │ Application │                                         │
│  └──────┬──────┘                                         │
│         │                                                │
│    ┌────┴────┬────────┬────────┐                        │
│    │         │        │        │                        │
│    ▼         ▼        ▼        ▼                        │
│ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐                    │
│ │Postgre││Redis │ │Elastic││ S3   │                    │
│ │ SQL   ││Cache │ │Search ││Object│                    │
│ └──────┘ └──────┘ └──────┘ └──────┘                    │
│                                                          │
│  Use Cases:                                              │
│  • PostgreSQL: Transactional data (orders, users)       │
│  • Redis: Session cache, rate limiting                  │
│  • Elasticsearch: Full-text search                      │
│  • S3: File storage (images, documents)                 │
│                                                          │
│  Right tool for right job! 🔧                           │
└──────────────────────────────────────────────────────────┘
```

---

## 💡 Key Takeaways

1. **SQL databases** provide strong ACID guarantees
2. **PostgreSQL** is the gold standard for ACID compliance
3. **NoSQL databases** trade consistency for scalability
4. **SQLite** is perfect for development, not production
5. **MongoDB** has improved ACID support (4.0+)
6. **Redis** is great for caching, not primary storage
7. **Choose based on use case**, not hype
8. **Hybrid architectures** use multiple databases

---

## 📊 Comparison Summary

| Feature | PostgreSQL | MySQL | SQLite | MongoDB | Redis |
|---------|-----------|-------|--------|---------|-------|
| **ACID** | ✅✅✅ | ✅✅✅ | ✅✅ | ⚠️ | ⚠️ |
| **Concurrency** | Excellent | Good | Limited | Good | Excellent |
| **Scaling** | Vertical | Both | Single | Horizontal | Both |
| **Complexity** | Medium | Medium | Low | Medium | Low |
| **Speed** | Fast | Fast | Fast | Very Fast | Fastest |
| **Use Case** | Production | Web Apps | Dev/Embedded | Flexible | Cache |

---

## 🎯 Next Steps

Practice with the exercises:
1. [Exercise 1: Multi-Database Setup](exercises/ex1_multi_database.py)
2. [Exercise 2: ACID Testing](exercises/ex2_acid_testing.py)
3. [Exercise 3: Performance Comparison](exercises/ex3_performance.py)
4. [Exercise 4: MongoDB Integration](exercises/ex4_mongodb.py)

