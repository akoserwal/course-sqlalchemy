# Session 2: ACID Properties Deep Dive

**Duration**: 2 hours  
**Difficulty**: Intermediate

## 🎯 Learning Objectives

By the end of this session, you will:
- Deeply understand each ACID property
- See real-world examples of ACID violations
- Implement ACID-compliant transactions
- Understand isolation levels and their trade-offs
- Debug and fix transaction-related bugs

## 📖 Topics Covered

1. **Atomicity** - All or Nothing (30 min)
2. **Consistency** - Maintaining Invariants (30 min)
3. **Isolation** - Concurrent Transactions (40 min)
4. **Durability** - Persistence Guarantees (20 min)

## 📚 Read First

Start with [theory.md](theory.md) to understand the concepts.

## 💻 Exercises

### Exercise 1: Breaking and Fixing Atomicity (20 minutes)
**File**: `exercises/ex1_atomicity.py`

Learn what happens when transactions are not atomic and how to fix it.

### Exercise 2: Enforcing Consistency (25 minutes)
**File**: `exercises/ex2_consistency.py`

Implement database constraints and application-level validation to maintain consistency.

### Exercise 3: Isolation Levels in Action (35 minutes)
**File**: `exercises/ex3_isolation.py`

Explore different isolation levels and their effects on concurrent transactions.

### Exercise 4: Testing Durability (15 minutes)
**File**: `exercises/ex4_durability.py`

Understand how databases ensure data is never lost after commit.

### Challenge Exercise: Banking System (25 minutes)
**File**: `exercises/challenge_banking.py`

Build a complete banking system that demonstrates all ACID properties.

## ✅ Session Checklist

- [ ] Read all theory material
- [ ] Complete Exercise 1: Atomicity
- [ ] Complete Exercise 2: Consistency
- [ ] Complete Exercise 3: Isolation
- [ ] Complete Exercise 4: Durability
- [ ] Complete Challenge: Banking System
- [ ] Understand all four ACID properties in depth
- [ ] Can identify ACID violations in code

## 🔗 Links

- **Previous**: [Session 1: Introduction](../session_01_introduction/README.md)
- **Next**: [Session 3: ORM Fundamentals](../session_03_orm_fundamentals/README.md)

