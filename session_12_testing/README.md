# Session 12: Testing with SQLAlchemy

**Duration**: 2-3 hours  
**Difficulty**: Intermediate

## 🎯 Learning Objectives

By the end of this session, you will be able to:

- Set up test databases and fixtures
- Write unit tests for models and business logic
- Write integration tests for database operations
- Use pytest fixtures effectively
- Mock external dependencies
- Test transactions and concurrency
- Achieve high test coverage
- Implement Test-Driven Development (TDD) with SQLAlchemy

---

## 📚 Session Content

###  1. Why Test Database Code? (15 minutes)

**Common Misconceptions:**
- "The database is tested by the database vendor"
- "Testing databases is slow and complicated"
- "Integration tests are enough"

**Reality:**
- Business logic bugs are common
- Schema changes break applications
- Concurrency issues are hard to catch
- Performance regressions happen

**What to Test:**
- Model constraints and validation
- Business logic
- Relationship traversal
- Query correctness
- Transaction behavior
- Error handling

---

### 2. Testing Strategies (20 minutes)

#### Unit Tests
**What**: Test individual components in isolation
**How**: Mock database, test pure business logic
**Speed**: ⚡ Very fast (< 1ms per test)
**Coverage**: Logic, validation, calculations

#### Integration Tests  
**What**: Test with real database
**How**: Use test database, real queries
**Speed**: 🐢 Slower (10-100ms per test)
**Coverage**: Queries, relationships, constraints

#### End-to-End Tests
**What**: Test entire workflows
**How**: Full application stack
**Speed**: 🐌 Slowest (100ms-1s per test)
**Coverage**: User scenarios, API endpoints

**The Testing Pyramid:**
```
        /\
       /E2E\       ← Few, slow, brittle
      /______\
     /        \
    /Integration\ ← Some, medium speed
   /_____________\
  /              \
 /  Unit Tests    \ ← Many, fast, reliable
/___________________\
```

---

### 3. Test Database Setup (20 minutes)

**Options:**
1. **SQLite in-memory** - Fastest, disposable
2. **Docker containers** - Isolated, matches production
3. **Test schema** - Separate from dev database
4. **Transaction rollback** - Fast cleanup

**Best Practice:**
- Use SQLite for speed when possible
- Use real database for database-specific features
- Never test on production database!

---

### 4. Pytest Basics (15 minutes)

**Why pytest?**
- Simple syntax
- Powerful fixtures
- Great plugins
- Industry standard

**Key Concepts:**
- Test functions (test_*)
- Fixtures (@pytest.fixture)
- Assertions (assert x == y)
- Parametrization (@pytest.mark.parametrize)

---

### 5. Fixtures for Database Testing (30 minutes)

**Essential Fixtures:**
- `engine`: Database engine
- `session`: Clean session per test
- `test_data`: Seed data
- `cleanup`: Rollback after test

**Fixture Scopes:**
- `function`: New instance per test (default)
- `class`: Shared across test class
- `module`: Shared across file
- `session`: Once per test session

---

### 6. Unit Testing Models (25 minutes)

**What to Test:**
- Validation logic
- Computed properties
- Business methods
- Relationships (lazy)

**Example:**
```python
def test_user_full_name():
    user = User(first_name="John", last_name="Doe")
    assert user.full_name == "John Doe"
```

---

### 7. Integration Testing Queries (30 minutes)

**What to Test:**
- CRUD operations
- Complex queries
- Joins and relationships
- Aggregations
- Query performance

**Pattern:**
```python
def test_find_active_users(session):
    # Arrange: Create test data
    session.add(User(name="Active", is_active=True))
    session.add(User(name="Inactive", is_active=False))
    session.commit()
    
    # Act: Execute query
    result = session.query(User).filter(User.is_active == True).all()
    
    # Assert: Verify results
    assert len(result) == 1
    assert result[0].name == "Active"
```

---

### 8. Testing Transactions (20 minutes)

**What to Test:**
- Atomicity (all or nothing)
- Rollback behavior
- Nested transactions
- Savepoints

---

### 9. Testing Concurrency (20 minutes)

**What to Test:**
- Race conditions
- Deadlocks
- Isolation levels
- Optimistic locking

**Tools:**
- Threading
- multiprocessing
- pytest-xdist

---

### 10. Mocking and Test Doubles (15 minutes)

**When to Mock:**
- External APIs
- Slow operations
- Third-party services

**What NOT to Mock:**
- Database in integration tests
- Models
- SQLAlchemy itself

---

## 🎯 Key Concepts

### Test Isolation
Every test should be independent. No test should rely on another test's data.

### Test Data Builders
Create reusable functions to build test data:
```python
def create_user(**kwargs):
    defaults = {"name": "Test User", "email": "test@example.com"}
    defaults.update(kwargs)
    return User(**defaults)
```

### Arrange-Act-Assert Pattern
```python
def test_something():
    # Arrange: Set up test data
    user = create_user()
    
    # Act: Perform action
    result = user.do_something()
    
    # Assert: Verify outcome
    assert result == expected
```

---

## 💻 Hands-On Exercises

### Exercise 1: Basic Test Setup
Set up pytest with SQLAlchemy fixtures

### Exercise 2: Model Unit Tests
Test model validation and business logic

### Exercise 3: Query Integration Tests
Test complex database queries

### Exercise 4: Transaction Testing
Test transaction rollback and atomicity

### Exercise 5: TDD Workflow
Build a feature using Test-Driven Development

---

## 📊 Testing Best Practices

### DO:
✅ Test business logic thoroughly
✅ Use descriptive test names
✅ Keep tests fast
✅ Test edge cases
✅ Use fixtures for setup
✅ Test error conditions
✅ Maintain test independence

### DON'T:
❌ Test framework code (SQLAlchemy itself)
❌ Share state between tests
❌ Write slow tests without reason
❌ Test implementation details
❌ Ignore flaky tests
❌ Skip cleanup
❌ Test on production data

---

## 🔧 Tools and Libraries

- **pytest**: Test framework
- **pytest-cov**: Coverage reporting
- **factory-boy**: Test data factories
- **faker**: Fake data generation
- **pytest-xdist**: Parallel testing
- **pytest-benchmark**: Performance testing

---

## 📈 Test Coverage

**What to Aim For:**
- Overall: 80-90% coverage
- Business logic: 95-100%
- Models: 90-95%
- Integration points: 80-85%

**How to Measure:**
```bash
pytest --cov=yourapp --cov-report=html
```

---

## 🚀 Getting Started

1. Read the theory document
2. Complete the exercises in order
3. Run the test suite
4. Analyze coverage report
5. Practice TDD on a new feature

---

## 📚 Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Testing SQLAlchemy Applications](https://docs.sqlalchemy.org/en/14/orm/session_transaction.html#testing)
- [Factory Boy](https://factoryboy.readthedocs.io/)

---

**Next Session**: [Session 13: Security Best Practices](../session_13_security/README.md)
**Previous Session**: [Session 11: Mastering Database Indexes](../session_11_indexing/README.md)

---

Ready to write rock-solid tests? Let's go! 🧪

