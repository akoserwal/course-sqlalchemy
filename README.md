# Complete Course: ACID, ORM & SQLAlchemy

## 🎯 Course Overview

This comprehensive course teaches database fundamentals (ACID properties), Object-Relational Mapping (ORM) concepts, and practical SQLAlchemy development. Through 28+ hours of structured sessions with hands-on exercises, you'll master database interactions in Python applications from fundamentals to production-ready patterns.

## 👥 Target Audience

- Python developers new to databases
- Backend engineers wanting to understand ORMs deeply
- Anyone building data-driven applications
- Developers transitioning from raw SQL to ORMs

## 📋 Prerequisites

- Basic Python knowledge (classes, functions, data structures)
- Understanding of SQL basics (SELECT, INSERT, UPDATE, DELETE)
- Python 3.8+ installed
- Text editor or IDE

## 🏗️ Course Structure

### **Session 1: Introduction to ACID and ORMs** (1 hour)
- What are databases and why do they matter?
- Introduction to ACID properties
- What is an ORM and why use one?
- SQLAlchemy ecosystem overview
- **Exercise**: Setting up your environment

### **Session 2: ACID Properties Deep Dive** (2 hours)
- **A**tomicity: All or nothing transactions
- **C**onsistency: Data integrity and constraints
- **I**solation: Concurrent transaction handling
- **D**urability: Data persistence guarantees
- **Exercise**: Demonstrating ACID violations and fixes

### **Session 3: ORM Fundamentals** (2 hours)
- Object-Relational Impedance Mismatch
- ORM design patterns (Active Record, Data Mapper)
- Benefits and drawbacks of ORMs
- When to use ORM vs raw SQL
- **Exercise**: Design an ORM mapping strategy

### **Session 4: SQLAlchemy Core** (2 hours)
- Engine and connection management
- MetaData and Table definitions
- SQL Expression Language
- Executing statements
- **Exercise**: Building queries with Core

### **Session 5: SQLAlchemy ORM Basics** (3 hours)
- Declarative Base and model definitions
- Session management
- CRUD operations
- Querying with ORM
- **Exercise**: Building a simple application

### **Session 6: Advanced SQLAlchemy Relationships** (2 hours)
- One-to-Many relationships
- Many-to-Many relationships
- Eager vs Lazy loading
- Join strategies
- **Exercise**: Complex data models

### **Session 7: Transactions and ACID in Practice** (2 hours)
- Transaction management in SQLAlchemy
- Isolation levels
- Handling concurrent access
- Rollback and error handling
- **Exercise**: Building a banking system

### **Session 8: Performance and Best Practices** (2 hours)
- N+1 query problem
- Batch operations
- Connection pooling
- Migrations with Alembic
- **Exercise**: Optimizing slow queries

### **Session 9: Database Comparison** (2 hours)
- ACID in different databases (PostgreSQL, MySQL, SQLite)
- NoSQL databases (MongoDB, Redis, Cassandra)
- ORM support across databases
- Choosing the right database
- **Exercise**: Multi-database setup and comparison

### **Session 10: Database Design & Optimization** (3 hours)
- Database normalization (1NF through BCNF)
- Strategic denormalization for performance
- Read-heavy vs write-heavy optimization
- Indexing strategies
- Complete e-commerce design case study
- **Exercise**: Design optimized database schemas

### **Session 11: Mastering Database Indexes** (2.5 hours)
- How indexes work internally (B-Tree structure)
- Index types (B-Tree, Hash, GIN, GiST, BRIN)
- Composite indexes and column order
- Covering indexes (index-only scans)
- Partial and expression indexes
- Index analysis and maintenance
- **Exercise**: Performance testing and optimization

### **Session 12: Testing with SQLAlchemy** (2-3 hours) 🆕
- Testing strategies (unit, integration, E2E)
- pytest and fixtures
- Test database setup
- Unit testing models
- Integration testing queries
- Testing transactions and concurrency
- Mocking strategies
- Test-Driven Development (TDD)
- **Exercise**: Building a test suite

### **Session 13: Security Best Practices** (2-3 hours) 🆕
- SQL injection and prevention
- Secure credential management
- Input validation and sanitization
- Row-level security patterns
- Audit logging
- Sensitive data handling
- Security checklist
- **Exercise**: Securing your application

### **Session 14: Async SQLAlchemy (Optional)** (2-3 hours) 🆕
- AsyncEngine and AsyncSession
- Async ORM querying
- FastAPI integration patterns
- When to use async (I/O-bound workloads)
- **Exercise**: Async basics and FastAPI integration

### **Real-World Projects** (8+ hours)
- Project 1: E-commerce Order System
- Project 2: Blog with Comments and Tags
- Project 3: Banking Transaction System
- Project 4: Task Management with Teams
- Project 5: Social Media Analytics (Advanced - Design & Performance)

## 🛠️ Setup Instructions

1. **Clone or download this repository**

2. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Verify installation**:
```bash
python -c "import sqlalchemy; print(sqlalchemy.__version__)"
```

## 📚 Course Materials Structure

```
c-sqlalchemy/
├── README.md (this file)
├── requirements.txt
├── session_01_introduction/
│   ├── README.md
│   ├── theory.md
│   └── exercises/
├── session_02_acid_deep_dive/
│   ├── README.md
│   ├── theory.md
│   └── exercises/
├── session_03_orm_fundamentals/
│   ├── README.md
│   ├── theory.md
│   └── exercises/
├── session_04_sqlalchemy_core/
│   ├── README.md
│   ├── theory.md
│   └── exercises/
├── session_05_orm_basics/
│   ├── README.md
│   ├── theory.md
│   └── exercises/
├── session_06_relationships/
│   ├── README.md
│   ├── theory.md
│   └── exercises/
├── session_07_transactions/
│   ├── README.md
│   ├── theory.md
│   └── exercises/
├── session_08_performance/
│   ├── README.md
│   ├── theory.md
│   └── exercises/
└── real_world_projects/
    ├── project_01_ecommerce/
    ├── project_02_blog/
    ├── project_03_banking/
    └── project_04_task_management/
```

## 🎓 Learning Approach

1. **Theory First**: Each session starts with concepts
2. **Live Coding**: Follow along with examples
3. **Guided Exercises**: Practice with hints
4. **Independent Work**: Solve challenges on your own
5. **Real-World Projects**: Apply everything learned

## ✅ Learning Outcomes

By the end of this course, you will be able to:

- ✅ Explain and implement ACID properties in applications
- ✅ Understand the ORM pattern and its trade-offs
- ✅ Build applications using SQLAlchemy Core and ORM
- ✅ Design complex database schemas with relationships
- ✅ Handle transactions and concurrent access properly
- ✅ Optimize database queries for performance
- ✅ Test database code professionally 🆕
- ✅ Secure applications against SQL injection 🆕
- ✅ Manage schema changes with Alembic 🆕
- ✅ Build production-ready database applications

## 📖 Additional Resources

- [SQLAlchemy Official Documentation](https://docs.sqlalchemy.org/)
- [Database Design for Mere Mortals](https://www.amazon.com/Database-Design-Mere-Mortals-Hands/dp/0321884493)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Error Handling Guide](ERROR_HANDLING_GUIDE.md)

 

## 🤝 Contributing

Found an error or want to improve the course? Feel free to submit issues or pull requests!

## 📜 License

This course material is provided for educational purposes.

---

### Session 9: Database Comparison (2 hours)

**[Start Session 9](session_09_database_comparison/README.md)**

---

**Ready to start?** Head to [Session 1: Introduction](session_01_introduction/README.md)

