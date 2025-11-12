# Session 11: Mastering Database Indexes

**Duration**: 2.5 hours  
**Difficulty**: Intermediate to Advanced

## 🎯 Learning Objectives

By the end of this session, you will:

- ✅ Understand how indexes work internally (B-Tree structure)
- ✅ Know all major index types and when to use them
- ✅ Create effective single-column and composite indexes
- ✅ Use covering indexes to eliminate table lookups
- ✅ Implement partial and expression indexes
- ✅ Analyze and optimize index usage
- ✅ Avoid common indexing pitfalls
- ✅ Measure index performance impact

---

## 📚 Topics Covered

### Part 1: Index Fundamentals (45 min)
1. **How Indexes Work**
   - What is an index?
   - B-Tree structure explained
   - Index vs Table Scan
   - The cost of indexes

2. **Index Types**
   - B-Tree (default, most common)
   - Hash indexes
   - GIN (Generalized Inverted Index)
   - GiST (Generalized Search Tree)
   - BRIN (Block Range Index)

### Part 2: Advanced Indexing (60 min)
3. **Composite Indexes**
   - Column order matters!
   - Left-prefix rule
   - When to use composite indexes

4. **Specialized Indexes**
   - Covering indexes (index-only scans)
   - Partial indexes (filtered)
   - Expression indexes (functional)
   - Unique indexes

### Part 3: Optimization & Maintenance (45 min)
5. **Index Analysis**
   - Finding missing indexes
   - Identifying unused indexes
   - Query execution plans (EXPLAIN)
   - Index statistics

6. **Best Practices**
   - Index naming conventions
   - Maintenance strategies
   - Avoiding common mistakes
   - Performance monitoring

---

## 🛠️ Exercises

### Exercise 1: Index Performance Comparison
Test table scan vs indexed lookup on 1 million rows.

**File**: `exercises/ex1_index_performance.py`

### Exercise 2: Composite Index Optimization
Learn column order and left-prefix rule.

**File**: `exercises/ex2_composite_indexes.py`

### Exercise 3: Covering Indexes
Eliminate table lookups with covering indexes.

**File**: `exercises/ex3_covering_indexes.py`

### Exercise 4: Partial & Expression Indexes
Use advanced index types for specific scenarios.

**File**: `exercises/ex4_advanced_indexes.py`

### Exercise 5: Index Analysis & Optimization
Find and fix slow queries using index analysis.

**File**: `exercises/ex5_index_analysis.py`

---

## 📖 Study Materials

1. **Read**: `theory.md` - Complete indexing guide with diagrams
2. **Practice**: Work through exercises sequentially
3. **Experiment**: Test with different data sizes

---

## 🎯 Prerequisites

- Completed Sessions 1-5 (SQLAlchemy basics)
- Understanding of queries (WHERE, JOIN, ORDER BY)
- Basic performance concepts

---

## ⏱️ Time Allocation

| Activity | Time |
|----------|------|
| Theory Reading | 40 min |
| Exercise 1 (Performance) | 20 min |
| Exercise 2 (Composite) | 25 min |
| Exercise 3 (Covering) | 25 min |
| Exercise 4 (Advanced) | 30 min |
| Exercise 5 (Analysis) | 30 min |
| **Total** | **2.5 hours** |

---

## 🚀 Getting Started

1. Read the theory document thoroughly
2. Understand how B-Tree indexes work
3. Work through exercises with increasing complexity
4. Analyze query plans to see indexes in action

**Start with**: [Indexing Theory](theory.md)

---

## 🎓 Key Takeaways

After this session, you'll know:

- How indexes work under the hood
- When to add an index (and when NOT to)
- How to create optimal composite indexes
- Advanced indexing techniques
- How to analyze and debug index performance
- Common pitfalls and how to avoid them

Let's master database indexes! 🚀

