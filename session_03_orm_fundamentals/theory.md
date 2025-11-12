# Session 3: Theory - ORM Fundamentals

## Introduction

Object-Relational Mapping (ORM) is a powerful technique, but it's not magic. Understanding the fundamental concepts behind ORMs will help you use them effectively and avoid common pitfalls.

---

## 1. The Object-Relational Impedance Mismatch

The "impedance mismatch" refers to the conceptual and technical differences between object-oriented programming and relational databases.

```
Two Different Worlds:

┌──────────────────────────────────────────────────────────┐
│          Object-Oriented World (Python)                  │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  class User:                      class Order:           │
│      def __init__(self):              def __init__(self):│
│          self.name = "Alice"             self.total = 100│
│          self.orders = []  ◄──┐          self.user = ... │
│                               │                ▲         │
│      def get_total(self):     └────────────────┘         │
│          return sum(...)         Direct References       │
│                                                          │
└──────────────────────────────────────────────────────────┘
                            │
                            │ ORM bridges the gap
                            │
┌──────────────────────────▼───────────────────────────────┐
│           Relational World (Database)                    │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  users table:            orders table:                   │
│  ┌────┬───────┐         ┌────┬─────────┬───────┐        │
│  │ id │ name  │         │ id │ user_id │ total │        │
│  ├────┼───────┤         ├────┼─────────┼───────┤        │
│  │ 1  │ Alice │◄────────│ 1  │    1    │  100  │        │
│  │ 2  │ Bob   │         │ 2  │    1    │  200  │        │
│  └────┴───────┘         └────┴─────────┴───────┘        │
│                              Foreign Key                 │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### Core Differences

| Concept | Object-Oriented World | Relational World |
|---------|----------------------|------------------|
| **Structure** | Objects with methods | Tables with data only |
| **Identity** | Object identity (`is`) | Primary keys |
| **Equality** | Can override `==` | Value comparison |
| **Relationships** | References | Foreign keys + JOINs |
| **Inheritance** | Native support | No native support |
| **Polymorphism** | Method overriding | Not supported |
| **Encapsulation** | Private/public | All data accessible |
| **Collections** | Lists, Sets, Dicts | No native collections |

### Problem 1: Identity vs Equality

```python
# In Python (object-oriented)
user1 = User(id=1, name="Alice")
user2 = User(id=1, name="Alice")

print(user1 == user2)  # Depends on __eq__ implementation
print(user1 is user2)  # False - different objects in memory

# In SQL (relational)
SELECT * FROM users WHERE id = 1;  # Returns same row every time
# No concept of "different instances" of the same row
```

**ORM Solution**: Identity Map pattern - one Python object per database row:

```python
session = Session(engine)
user1 = session.get(User, 1)
user2 = session.get(User, 1)
print(user1 is user2)  # True! Same Python object
```

### Problem 2: Relationships

```python
# Object-oriented: Direct references
class User:
    def __init__(self):
        self.orders = []  # Direct reference to Order objects

class Order:
    def __init__(self, user):
        self.user = user  # Direct reference to User object

# Relational: Foreign keys + JOINs
"""
users table:
  id | name

orders table:
  id | user_id | total   (user_id references users.id)
  
To get user's orders:
  SELECT * FROM orders WHERE user_id = ?
  
To get order's user:
  SELECT users.* FROM users 
  JOIN orders ON users.id = orders.user_id 
  WHERE orders.id = ?
"""
```

**ORM Solution**: Relationship properties that look like attributes but trigger queries:

```python
user = session.get(User, 1)
orders = user.orders  # Looks like an attribute, actually runs a query!
```

### Problem 3: Inheritance

```python
# Object-oriented: Natural inheritance
class Animal:
    def __init__(self, name):
        self.name = name

class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)
        self.breed = breed

class Cat(Animal):
    def __init__(self, name, lives):
        super().__init__(name)
        self.lives = lives

# Relational: NO INHERITANCE!
# How do we represent this?
```

**ORM Solutions**: Three strategies:

#### Strategy 1: Single Table Inheritance

One table for all types:

```sql
CREATE TABLE animals (
    id INTEGER PRIMARY KEY,
    type VARCHAR(50),        -- 'dog' or 'cat'
    name VARCHAR(100),       -- Common to all
    breed VARCHAR(50),       -- Only for dogs (NULL for cats)
    lives INTEGER            -- Only for cats (NULL for dogs)
);
```

**Pros**: Simple, fast (no joins)  
**Cons**: Wasted space (NULL columns), table grows wide

#### Strategy 2: Class Table Inheritance

Separate tables joined by foreign keys:

```sql
CREATE TABLE animals (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100)
);

CREATE TABLE dogs (
    id INTEGER PRIMARY KEY,
    breed VARCHAR(50),
    FOREIGN KEY (id) REFERENCES animals(id)
);

CREATE TABLE cats (
    id INTEGER PRIMARY KEY,
    lives INTEGER,
    FOREIGN KEY (id) REFERENCES animals(id)
);
```

**Pros**: Normalized, no wasted space  
**Cons**: Requires JOINs, slower

#### Strategy 3: Concrete Table Inheritance

Completely separate tables:

```sql
CREATE TABLE dogs (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100),
    breed VARCHAR(50)
);

CREATE TABLE cats (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100),
    lives INTEGER
);
```

**Pros**: Fast, no joins  
**Cons**: Can't query all animals easily, duplicated columns

### Problem 4: Collections

```python
# Object-oriented: Rich collection types
class User:
    def __init__(self):
        self.favorite_tags = {'python', 'sql', 'databases'}  # Set
        self.metadata = {'joined': '2024-01-01', 'verified': True}  # Dict

# Relational: Only tables
# Must create separate tables for collections!
"""
users table:
  id | name

user_tags table:
  user_id | tag
  
user_metadata table:
  user_id | key | value
"""
```

---

## 2. ORM Design Patterns

```
ORM Pattern Comparison:

┌────────────────────────────────────────────────────────────┐
│              ACTIVE RECORD PATTERN                         │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  ┌─────────────────────────────────┐                      │
│  │         User Object             │                      │
│  ├─────────────────────────────────┤                      │
│  │ • id, name, email (data)        │                      │
│  │ • save()          (persistence) │◄── Mixed together    │
│  │ • delete()        (persistence) │                      │
│  │ • update()        (persistence) │                      │
│  │ • send_email()    (business)    │                      │
│  └─────────────────────────────────┘                      │
│                                                            │
│  Pros: Simple, Less code                                   │
│  Cons: Tight coupling, Hard to test                        │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│              DATA MAPPER PATTERN                           │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  ┌──────────────────┐         ┌──────────────────┐        │
│  │   User Object    │         │   User Mapper    │        │
│  ├──────────────────┤         ├──────────────────┤        │
│  │ • id             │         │ • save(user)     │        │
│  │ • name           │◄────────│ • delete(user)   │        │
│  │ • email          │  Keeps  │ • find(id)       │        │
│  │ • send_email()   │  Apart  │ • update(user)   │        │
│  └──────────────────┘         └──────────────────┘        │
│   (Pure Domain Logic)          (Pure Persistence)         │
│                                                            │
│  Pros: Clean separation, Easy to test                      │
│  Cons: More code, More complexity                          │
└────────────────────────────────────────────────────────────┘
```

### Pattern 1: Active Record

**Concept**: Database records are objects that know how to save/load themselves.

```python
# Active Record style (not standard SQLAlchemy, but conceptually)
class User(ActiveRecord):
    name = StringField()
    email = StringField()

# Objects have database methods
user = User(name="Alice", email="alice@example.com")
user.save()  # Object saves itself

user.name = "Alice Smith"
user.save()  # Object updates itself

user.delete()  # Object deletes itself

# Class has query methods
users = User.find_by(name="Alice")
user = User.find(id=1)
```

**Pros**:
- Simple, intuitive
- Good for simple CRUD apps
- Less boilerplate

**Cons**:
- Tight coupling (domain logic mixed with persistence)
- Hard to test (can't test business logic without database)
- Difficult to swap persistence layer

**Used by**: Ruby on Rails, Laravel, Django ORM

### Pattern 2: Data Mapper

**Concept**: Separate objects from database persistence logic.

```python
# Data Mapper style (SQLAlchemy's approach)

# Domain object (no database knowledge)
class User:
    def __init__(self, name, email):
        self.name = name
        self.email = email
    
    def send_welcome_email(self):
        # Pure business logic, no database code
        pass

# Separate mapper handles persistence
class UserMapper:
    def insert(self, user):
        # Save user to database
        pass
    
    def update(self, user):
        # Update user in database
        pass
    
    def find(self, id):
        # Load user from database
        return User(...)

# Usage
user = User(name="Alice", email="alice@example.com")
mapper = UserMapper()
mapper.insert(user)  # Mapper handles persistence

# SQLAlchemy's actual approach:
session.add(user)  # Session is the mapper
session.commit()
```

**Pros**:
- Clean separation of concerns
- Domain objects are independent
- Easy to test business logic
- Flexible persistence

**Cons**:
- More boilerplate
- Steeper learning curve
- Need to manage sessions/mappers

**Used by**: SQLAlchemy, Hibernate (Java), Doctrine (PHP)

### Pattern 3: Repository Pattern

**Concept**: Collection-like interface for accessing domain objects.

```python
# Repository interface
class UserRepository:
    def __init__(self, session):
        self.session = session
    
    def add(self, user):
        self.session.add(user)
    
    def get(self, id):
        return self.session.get(User, id)
    
    def find_by_email(self, email):
        return self.session.query(User).filter_by(email=email).first()
    
    def find_active_users(self):
        return self.session.query(User).filter_by(is_active=True).all()
    
    def remove(self, user):
        self.session.delete(user)

# Usage
repo = UserRepository(session)
user = repo.get(1)
user.name = "Updated"
# Implicit save through session
session.commit()
```

**Pros**:
- Clean abstraction
- Domain-specific queries
- Easy to mock for testing
- Hides ORM details from business logic

**Cons**:
- Additional layer of indirection
- More code to write
- Can be overkill for simple apps

---

## 3. Benefits of ORMs

```
Productivity Comparison:

WITHOUT ORM (Raw SQL):
──────────────────────
Lines of code: ~20
Time to write: 10 minutes
Maintenance: High
Type safety: None

┌────────────────────┐
│ SQL String         │
│ Parameter binding  │
│ Error handling     │
│ Result parsing     │
│ Type casting       │
│ Connection mgmt    │
└────────────────────┘

WITH ORM:
─────────
Lines of code: ~3
Time to write: 2 minutes
Maintenance: Low
Type safety: Yes

┌────────────────────┐
│ user = query(...)  │
└────────────────────┘

Productivity Gain: 5-10x! 🚀
```

### ✅ 1. Productivity

Write less code:

```python
# Without ORM: ~20 lines
conn = get_connection()
cursor = conn.cursor()
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
row = cursor.fetchone()
user = User(id=row[0], name=row[1], email=row[2], ...)
cursor.close()
conn.close()

# With ORM: 1 line
user = session.get(User, user_id)
```

### ✅ 2. Type Safety and IDE Support

```python
# IDE knows user.name exists and its type
user = session.get(User, 1)
user.name = "Alice"  # Autocomplete works!

# vs raw SQL
row = cursor.fetchone()
name = row[1]  # Is this name? Email? Index might be wrong!
```

### ✅ 3. Database Portability

```python
# Same code works on different databases
engine = create_engine('sqlite:///app.db')
# or
engine = create_engine('postgresql://localhost/app')
# or
engine = create_engine('mysql://localhost/app')

# Models and queries remain identical
```

### ✅ 4. Automatic Query Generation

```python
# Complex query in one line
users = session.query(User)\
    .filter(User.age > 18)\
    .filter(User.is_active == True)\
    .order_by(User.name)\
    .limit(10)\
    .all()

# vs building SQL strings with proper escaping, parameter binding, etc.
```

### ✅ 5. Relationship Management

```python
# ORM handles relationships
user.orders  # Automatically queries and loads
order.user   # Automatically loads user

# Without ORM: Manual JOIN queries every time
```

### ✅ 6. Security (SQL Injection Prevention)

```python
# ORM automatically escapes parameters
session.query(User).filter_by(email=user_input).first()

# vs dangerous string concatenation
cursor.execute(f"SELECT * FROM users WHERE email = '{user_input}'")  # DANGER!
```

---

## 4. Drawbacks of ORMs

### ❌ 1. Performance Overhead

ORMs add layers of abstraction:

```python
# ORM: Generates query, parses results, creates objects
users = session.query(User).all()

# Raw SQL: Direct query, minimal parsing
cursor.execute("SELECT * FROM users")
users = cursor.fetchall()
```

**Impact**: Usually negligible, but matters for high-performance queries.

### ❌ 2. N+1 Query Problem

```python
# Innocent-looking code
users = session.query(User).all()  # 1 query
for user in users:
    print(user.orders)  # N queries (one per user)!

# Total: 1 + N queries!
```

**Solution**: Eager loading:

```python
from sqlalchemy.orm import joinedload

users = session.query(User).options(joinedload(User.orders)).all()
# Now: 1 query with JOIN
```

### ❌ 3. Learning Curve

Understanding ORM concepts takes time:
- Identity map
- Lazy vs eager loading
- Session lifecycle
- Relationship patterns
- Query optimization

### ❌ 4. Leaky Abstraction

ORMs can't hide all database details:
- Connection pooling
- Transaction isolation
- Database-specific features
- Query optimization hints

```python
# Sometimes you need database-specific code
if engine.dialect.name == 'postgresql':
    # Use PostgreSQL-specific features
    pass
```

### ❌ 5. Complex Queries Can Be Awkward

```python
# Simple SQL
"""
SELECT u.name, COUNT(o.id) as order_count
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.name
HAVING COUNT(o.id) > 5
"""

# ORM version (verbose)
from sqlalchemy import func

result = session.query(
    User.name,
    func.count(Order.id).label('order_count')
)\
.outerjoin(Order)\
.group_by(User.name)\
.having(func.count(Order.id) > 5)\
.all()
```

---

## 5. When to Use ORM vs Raw SQL

### Use ORM When:

1. **Standard CRUD operations**
```python
user = session.get(User, 1)
user.name = "Updated"
session.commit()
```

2. **Traversing relationships**
```python
for order in user.orders:
    print(order.total)
```

3. **Simple queries**
```python
active_users = session.query(User).filter_by(is_active=True).all()
```

4. **Rapid development**
- Prototyping
- MVPs
- Internal tools

### Use Raw SQL When:

1. **Complex analytics**
```sql
WITH monthly_sales AS (
    SELECT 
        DATE_TRUNC('month', created_at) as month,
        SUM(total) as sales
    FROM orders
    GROUP BY month
)
SELECT 
    month,
    sales,
    LAG(sales) OVER (ORDER BY month) as previous_month
FROM monthly_sales;
```

2. **Bulk operations**
```python
# ORM: Slow (loads all objects)
users = session.query(User).all()
for user in users:
    user.status = 'inactive'

# Raw SQL: Fast (single query)
session.execute(text("UPDATE users SET status = 'inactive'"))
```

3. **Database-specific features**
```python
# PostgreSQL full-text search
session.execute(text("""
    SELECT * FROM articles 
    WHERE to_tsvector('english', content) @@ to_tsquery('python & database')
"""))
```

4. **Performance-critical queries**
- High-frequency reads
- Large result sets
- Mission-critical operations

### Hybrid Approach (Best Practice)

```python
# Use ORM for standard operations
user = session.query(User).filter_by(email=email).first()
order = Order(user=user, total=100)
session.add(order)
session.commit()

# Use raw SQL for analytics
report_data = session.execute(text("""
    SELECT 
        DATE_TRUNC('day', created_at) as date,
        COUNT(*) as orders,
        SUM(total) as revenue
    FROM orders
    WHERE created_at > :since
    GROUP BY date
    ORDER BY date
"""), {"since": last_week}).all()
```

---

## 6. ORM Anti-Patterns

### Anti-Pattern 1: Loading Everything

```python
# BAD: Load all users just to count
users = session.query(User).all()
count = len(users)

# GOOD: Let database count
count = session.query(User).count()
```

### Anti-Pattern 2: Updating in a Loop

```python
# BAD: N updates
for user in session.query(User).all():
    user.status = 'active'
    session.commit()  # Commit each time!

# GOOD: Single bulk update
session.query(User).update({'status': 'active'})
session.commit()
```

### Anti-Pattern 3: Not Using Eager Loading

```python
# BAD: N+1 queries
users = session.query(User).all()
for user in users:
    print(user.profile.bio)  # Query per user!

# GOOD: Eager load
users = session.query(User).options(joinedload(User.profile)).all()
for user in users:
    print(user.profile.bio)  # No extra queries
```

### Anti-Pattern 4: Long-Lived Sessions

```python
# BAD: Session lives too long
session = Session(engine)
# ... lots of code ...
# Session holds objects in memory, locks, etc.

# GOOD: Scoped sessions
with Session(engine) as session:
    # Do work
    session.commit()
# Session automatically closed
```

---

## 💡 Key Takeaways

1. **Impedance mismatch** is real - ORMs bridge OO and relational worlds
2. **Different patterns** (Active Record, Data Mapper) have different trade-offs
3. **ORMs boost productivity** but have performance costs
4. **Use the right tool**: ORM for CRUD, raw SQL for complex queries
5. **Avoid anti-patterns**: eager loading, bulk updates, scoped sessions

---

## 🎯 Next Steps

Practice with the exercises:
1. [Exercise 1: Modeling](exercises/ex1_modeling.py)
2. [Exercise 2: Patterns](exercises/ex2_patterns.py)
3. [Exercise 3: Anti-Patterns](exercises/ex3_anti_patterns.py)
4. [Exercise 4: Hybrid Approach](exercises/ex4_hybrid_approach.py)

