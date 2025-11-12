# Session 6: Theory - Advanced SQLAlchemy Relationships

## Introduction

Relationships are the heart of relational databases. SQLAlchemy's ORM makes it easy to model and traverse relationships using Python objects.

---

## 1. One-to-Many Relationships

The most common relationship type.

```
One-to-Many Relationship:

┌─────────────┐              ┌─────────────┐
│   Author    │              │    Book     │
├─────────────┤              ├─────────────┤
│ id (PK)     │◄─────────────│ id (PK)     │
│ name        │      ONE     │ title       │
│             │              │ author_id   │
│ books ──────┼──────────►   │ (FK)        │
│             │     MANY     │             │
└─────────────┘              └─────────────┘

One Author → Many Books
One Book → One Author

Example:
  J.K. Rowling
    ├─ Harry Potter 1
    ├─ Harry Potter 2
    └─ Harry Potter 3
```

### Basic Setup

```python
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship

class Author(Base):
    __tablename__ = 'authors'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    # One author has many books
    books = relationship('Book', back_populates='author')

class Book(Base):
    __tablename__ = 'books'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    author_id = Column(Integer, ForeignKey('authors.id'))
    
    # Many books belong to one author
    author = relationship('Author', back_populates='books')
```

### Usage

```python
# Create author with books
author = Author(name='J.K. Rowling')
book1 = Book(title='Harry Potter 1')
book2 = Book(title='Harry Potter 2')

author.books = [book1, book2]
session.add(author)
session.commit()

# Or add books individually
author.books.append(Book(title='Harry Potter 3'))
session.commit()

# Traverse relationship
print(f"Author: {author.name}")
for book in author.books:
    print(f"  - {book.title}")

# Reverse direction
print(f"Book: {book1.title}, Author: {book1.author.name}")
```

---

## 2. Many-to-Many Relationships

Requires an association table.

```
Many-to-Many Relationship:

┌────────────┐         ┌──────────────────┐         ┌────────────┐
│  Student   │         │  student_course  │         │   Course   │
├────────────┤         │ (Junction Table) │         ├────────────┤
│ id (PK)    │◄────────┤ student_id (FK)  │         │ id (PK)    │
│ name       │  MANY   │ course_id (FK)   │─────────┤ name       │
│            │         └──────────────────┘   MANY  │            │
│ courses ───┼────────────────────────────────────►│            │
│            │◄───────────────────────────────────┬─┤ students   │
└────────────┘                                    │ └────────────┘
                                                  │
Example:                                          │
  Alice                                           │
    ├─ Math                                       │
    ├─ Python                                     │
    └─ History ◄──────────────────────────────────┘
  Bob
    ├─ Math
    └─ Python

Math has: Alice, Bob
Python has: Alice, Bob
History has: Alice
```

### Basic Setup

```python
# Association table
student_course = Table(
    'student_course',
    Base.metadata,
    Column('student_id', ForeignKey('students.id'), primary_key=True),
    Column('course_id', ForeignKey('courses.id'), primary_key=True)
)

class Student(Base):
    __tablename__ = 'students'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    # Many students can take many courses
    courses = relationship('Course', secondary=student_course, back_populates='students')

class Course(Base):
    __tablename__ = 'courses'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    # Many courses can have many students
    students = relationship('Student', secondary=student_course, back_populates='courses')
```

### Usage

```python
# Create students and courses
alice = Student(name='Alice')
bob = Student(name='Bob')
math = Course(name='Mathematics')
python = Course(name='Python Programming')

# Enroll students
alice.courses = [math, python]
bob.courses = [python]

session.add_all([alice, bob, math, python])
session.commit()

# Query
for student in session.query(Student).all():
    print(f"{student.name} is enrolled in:")
    for course in student.courses:
        print(f"  - {course.name}")
```

### Association Object Pattern

When you need extra data on the relationship:

```python
class Enrollment(Base):
    __tablename__ = 'enrollments'
    
    student_id = Column(ForeignKey('students.id'), primary_key=True)
    course_id = Column(ForeignKey('courses.id'), primary_key=True)
    grade = Column(String(2))
    enrolled_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship('Student', back_populates='enrollments')
    course = relationship('Course', back_populates='enrollments')

class Student(Base):
    __tablename__ = 'students'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    enrollments = relationship('Enrollment', back_populates='student')

class Course(Base):
    __tablename__ = 'courses'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    enrollments = relationship('Enrollment', back_populates='course')

# Usage
alice = Student(name='Alice')
math = Course(name='Mathematics')
enrollment = Enrollment(student=alice, course=math, grade='A')
session.add(enrollment)
session.commit()

# Access
for enrollment in alice.enrollments:
    print(f"{enrollment.course.name}: {enrollment.grade}")
```

---

## 3. Lazy vs Eager Loading

```
Loading Strategy Comparison:

LAZY LOADING (Default):
────────────────────────
Query 1: SELECT * FROM authors
  → Returns: [Author 1, Author 2, Author 3]

Access author.books:
  Query 2: SELECT * FROM books WHERE author_id = 1
  Query 3: SELECT * FROM books WHERE author_id = 2
  Query 4: SELECT * FROM books WHERE author_id = 3

Total: 4 queries (N+1 problem!)


EAGER LOADING (joinedload):
───────────────────────────
Query 1: SELECT * FROM authors 
         LEFT JOIN books ON authors.id = books.author_id
  → Returns: All authors with their books

Total: 1 query ✅


EAGER LOADING (selectinload):
─────────────────────────────
Query 1: SELECT * FROM authors
  → Returns: [Author 1, Author 2, Author 3]
Query 2: SELECT * FROM books 
         WHERE author_id IN (1, 2, 3)
  → Returns: All books for these authors

Total: 2 queries ✅
```

### Lazy Loading (Default)

```python
# Query author (one query)
author = session.query(Author).first()

# Access books (triggers another query!)
for book in author.books:  # N+1 problem!
    print(book.title)
```

### Eager Loading with joinedload()

```python
from sqlalchemy.orm import joinedload

# Load author with books in ONE query (LEFT OUTER JOIN)
author = session.query(Author)\
    .options(joinedload(Author.books))\
    .first()

# No additional query needed
for book in author.books:
    print(book.title)
```

### Eager Loading with selectinload()

```python
from sqlalchemy.orm import selectinload

# Load authors, then books in SECOND query (SELECT IN)
authors = session.query(Author)\
    .options(selectinload(Author.books))\
    .all()

# Total: 2 queries regardless of number of authors
for author in authors:
    for book in author.books:
        print(book.title)
```

### Loading Strategies Comparison

| Strategy | SQL Pattern | Best For |
|----------|-------------|----------|
| **lazy** (default) | Query when accessed | Small datasets, rarely accessed relationships |
| **joinedload** | LEFT OUTER JOIN | One-to-one, small one-to-many |
| **selectinload** | Separate SELECT IN | Large one-to-many, many-to-many |
| **subqueryload** | Subquery JOIN | Complex queries |

---

## 4. Cascade Options

Control what happens to related objects when parent is deleted/updated.

```python
class Author(Base):
    __tablename__ = 'authors'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    # Cascade options
    books = relationship(
        'Book',
        back_populates='author',
        cascade='all, delete-orphan'  # Delete books when author deleted
    )

class Book(Base):
    __tablename__ = 'books'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    author_id = Column(Integer, ForeignKey('authors.id', ondelete='CASCADE'))
    
    author = relationship('Author', back_populates='books')
```

**Cascade Options:**
- `save-update`: Add related objects to session
- `delete`: Delete related objects
- `delete-orphan`: Delete if removed from parent collection
- `merge`: Merge related objects
- `all`: All of the above except delete-orphan

---

## 5. Self-Referential Relationships

Objects that reference themselves (e.g., employees and managers).

```python
class Employee(Base):
    __tablename__ = 'employees'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    manager_id = Column(Integer, ForeignKey('employees.id'))
    
    # Self-referential relationship
    manager = relationship(
        'Employee',
        remote_side=[id],  # Specifies the "one" side
        backref='subordinates'  # Automatic reverse relationship
    )

# Usage
ceo = Employee(name='CEO')
manager = Employee(name='Manager', manager=ceo)
employee = Employee(name='Employee', manager=manager)

session.add_all([ceo, manager, employee])
session.commit()

# Traverse
print(f"{employee.name}'s manager: {employee.manager.name}")
print(f"{manager.name}'s subordinates:")
for sub in manager.subordinates:
    print(f"  - {sub.name}")
```

---

## 6. The N+1 Query Problem

### The Problem

```python
# ONE query to get all authors
authors = session.query(Author).all()

# N queries (one per author) to get books
for author in authors:
    print(f"{author.name}:")
    for book in author.books:  # Lazy load!
        print(f"  - {book.title}")

# Total: 1 + N queries (bad!)
```

### Solution 1: joinedload

```python
authors = session.query(Author)\
    .options(joinedload(Author.books))\
    .all()

# Total: 1 query with JOIN
```

### Solution 2: selectinload

```python
authors = session.query(Author)\
    .options(selectinload(Author.books))\
    .all()

# Total: 2 queries (authors, then books)
```

### Nested Loading

```python
# Load authors -> books -> reviews (3 levels deep)
authors = session.query(Author)\
    .options(
        selectinload(Author.books)
        .selectinload(Book.reviews)
    )\
    .all()
```

---

## 7. Relationship Patterns

### One-to-One

```python
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50))
    
    # One-to-one: uselist=False
    profile = relationship('Profile', uselist=False, back_populates='user')

class Profile(Base):
    __tablename__ = 'profiles'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True)
    bio = Column(Text)
    
    user = relationship('User', back_populates='profile')
```

### Bidirectional vs Unidirectional

```python
# Bidirectional (both sides defined)
class Parent(Base):
    __tablename__ = 'parents'
    id = Column(Integer, primary_key=True)
    children = relationship('Child', back_populates='parent')

class Child(Base):
    __tablename__ = 'children'
    id = Column(Integer, primary_key=True)
    parent_id = Column(ForeignKey('parents.id'))
    parent = relationship('Parent', back_populates='children')

# Unidirectional (one side only)
class Parent(Base):
    __tablename__ = 'parents'
    id = Column(Integer, primary_key=True)
    children = relationship('Child')  # No back_populates

class Child(Base):
    __tablename__ = 'children'
    id = Column(Integer, primary_key=True)
    parent_id = Column(ForeignKey('parents.id'))
    # No relationship defined
```

---

## 💡 Key Takeaways

1. **One-to-Many**: Most common, use ForeignKey + relationship
2. **Many-to-Many**: Requires association table
3. **Eager Loading**: Prevents N+1 query problem
4. **Cascade**: Controls related object lifecycle
5. **Loading Strategies**: joinedload, selectinload, subqueryload
6. **Always profile queries**: Use echo=True to see SQL

---

## 🎯 Next Steps

Practice with the exercises:
1. [Exercise 1: One-to-Many](exercises/ex1_one_to_many.py)
2. [Exercise 2: Many-to-Many](exercises/ex2_many_to_many.py)
3. [Exercise 3: Loading Strategies](exercises/ex3_loading_strategies.py)
4. [Exercise 4: Complex Relationships](exercises/ex4_complex_relationships.py)
5. [Project: E-commerce Model](exercises/project_ecommerce.py)

