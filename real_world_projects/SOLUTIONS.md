# Real-World Projects - Solutions Guide

This document provides an overview of the complete solutions for all four real-world projects in this course.

## 📚 Table of Contents

1. [Project 1: E-commerce Order Management System](#project-1-e-commerce-order-management-system)
2. [Project 2: Blog Platform with Social Features](#project-2-blog-platform-with-social-features)
3. [Project 3: Banking and Transaction System](#project-3-banking-and-transaction-system)
4. [Project 4: Task Management System with Teams](#project-4-task-management-system-with-teams)
5. [Running the Solutions](#running-the-solutions)
6. [Key Learning Outcomes](#key-learning-outcomes)

---

## Project 1: E-commerce Order Management System

**Location:** `project_01_ecommerce/solution/`

### Architecture

```
solution/
├── models.py      # Database models
├── services.py    # Business logic
└── demo.py        # Working demonstration
```

### Key Features Implemented

✅ **Complex Relationships**
- One-to-Many: Users → Orders, Products → Categories
- Many-to-Many: Products ↔ Tags (via junction table)
- Self-referential: Categories (nested categories)

✅ **ACID Compliance**
- Atomic order creation (cart → order)
- Inventory management with locking
- Transaction rollback on errors

✅ **Business Logic**
- Shopping cart management
- Order processing with inventory deduction
- Payment processing
- Order cancellation with inventory restoration

### Models

| Model | Description | Key Features |
|-------|-------------|--------------|
| `User` | Customer account | Email validation, addresses |
| `Product` | Product catalog | Stock tracking, SKU, pricing |
| `Cart` | Shopping cart | One per user, calculated total |
| `Order` | Customer order | Status tracking, audit trail |
| `Payment` | Payment record | Transaction ID, status |

### Services

**CartService**
- `add_to_cart()` - Add items with stock validation
- `update_cart_item()` - Modify quantities
- `clear_cart()` - Remove all items

**OrderService**
- `create_order_from_cart()` - Atomic order creation
- `cancel_order()` - Reverse order and restore inventory
- `update_order_status()` - Track order progress

**InventoryService**
- `check_availability()` - Verify stock
- `reserve_stock()` - Lock inventory with pessimistic locking
- `get_low_stock_products()` - Inventory alerts

### Running the Demo

```bash
cd project_01_ecommerce/solution
python demo.py
```

### What You'll See

1. ✅ Product and user creation
2. ✅ Shopping cart workflow
3. ✅ Atomic order creation with inventory deduction
4. ✅ Error handling (insufficient stock)
5. ✅ Order cancellation with inventory restoration

---

## Project 2: Blog Platform with Social Features

**Location:** `project_02_blog/solution/`

### Key Features Implemented

✅ **Self-Referential Relationships**
- User followers/following (social network)
- Nested comments (comment threads)
- Nested categories

✅ **Many-to-Many Relationships**
- Posts ↔ Tags
- Posts ↔ Users (likes)
- Users ↔ Users (followers)

✅ **Soft Deletes**
- Posts can be deleted but recovered
- Comments can be deleted (show "[deleted]")
- Audit trail preserved

✅ **Social Features**
- Follow/unfollow users
- Like/unlike posts
- Personalized feed based on follows
- Nested comment threads

### Models

| Model | Description | Key Features |
|-------|-------------|--------------|
| `User` | Blog author | Social graph (followers/following) |
| `Post` | Blog article | Soft delete, view count, likes |
| `Comment` | Post comment | Nested threads, soft delete |
| `Category` | Post category | Self-referential (subcategories) |
| `Tag` | Post tag | Many-to-Many with posts |

### Services

**UserService**
- `follow_user()` - Create follower relationship
- `unfollow_user()` - Remove follower relationship
- `get_followers()` - List followers
- `is_following()` - Check relationship

**PostService**
- `create_post()` - New post with tags
- `publish_post()` - Make post public
- `soft_delete_post()` - Reversible deletion
- `like_post()` - Add like
- `get_user_feed()` - Personalized content feed
- `get_trending_posts()` - Popular posts

**CommentService**
- `add_comment()` - Add comment or reply
- `soft_delete_comment()` - Soft delete
- `get_post_comments()` - Top-level comments
- `get_comment_thread()` - Nested replies

### Running the Demo

```bash
cd project_02_blog/solution
python demo.py
```

### What You'll See

1. ✅ Social network creation (follow/unfollow)
2. ✅ Post creation with tags
3. ✅ Like system
4. ✅ Nested comment threads
5. ✅ Soft delete and restore
6. ✅ Personalized feed generation

---

## Project 3: Banking and Transaction System

**Location:** `project_03_banking/solution/`

### Key Features Implemented

✅ **Strong ACID Compliance**
- Atomic transfers (both accounts or neither)
- Pessimistic locking (SELECT FOR UPDATE)
- Transaction rollback on any error
- Complete audit trail

✅ **Financial Operations**
- Deposits and withdrawals
- Account-to-account transfers
- Overdraft protection
- Transaction reversal (refunds)

✅ **Audit & Security**
- Immutable transaction records
- Balance snapshots (before/after)
- Version control for optimistic locking
- Comprehensive audit log

### Models

| Model | Description | Key Features |
|-------|-------------|--------------|
| `Customer` | Bank customer | Personal information, KYC data |
| `Account` | Bank account | Balance, overdraft, version control |
| `Transaction` | Financial transaction | Immutable, audit trail, status |
| `TransactionHold` | Pending holds | Authorization holds |
| `AuditLog` | Audit trail | Complete change history |

### Services

**AccountService**
- `create_account()` - New bank account
- `freeze_account()` - Lock account
- `unfreeze_account()` - Unlock account

**TransactionService**
- `deposit()` - Add funds (with locking)
- `withdraw()` - Remove funds (validate balance)
- `transfer()` - Atomic transfer between accounts
- `reverse_transaction()` - Refund/reversal
- `get_account_statement()` - Transaction history

### Transaction Flow (Transfer)

```
1. Lock both accounts (ORDER BY ID to prevent deadlock)
2. Validate both accounts are active/not frozen
3. Check sufficient funds (including overdraft)
4. Record balances BEFORE transaction
5. Deduct from source account
6. Add to destination account
7. Update version numbers
8. Record balances AFTER transaction
9. Commit (atomic!) or rollback on error
```

### Running the Demo

```bash
cd project_03_banking/solution
python demo.py
```

### What You'll See

1. ✅ Account creation with initial deposits
2. ✅ Basic transactions (deposit/withdraw)
3. ✅ **Atomic transfer** (THE CROWN JEWEL OF ACID!)
4. ✅ Error handling (insufficient funds)
5. ✅ Transaction reversal (refunds)
6. ✅ Overdraft protection
7. ✅ Account statement with full audit trail

---

## Project 4: Task Management System with Teams

**Location:** `project_04_task_management/solution/`

### Key Features Implemented

✅ **Team Management**
- Role-based permissions (Owner, Admin, Member)
- Team membership management
- Permission checking

✅ **Task Dependencies (DAG)**
- Tasks can depend on other tasks
- Cycle detection (prevents circular dependencies)
- Dependency validation before starting tasks
- Visual dependency tree

✅ **Rich Querying**
- User's assigned tasks
- Overdue tasks
- Tasks by status/priority
- Dependency analysis

✅ **Collaboration**
- Task comments
- Task assignment
- Tags and categorization
- Project organization

### Models

| Model | Description | Key Features |
|-------|-------------|--------------|
| `User` | Team member | Role, permissions |
| `Team` | Work team | Members with roles |
| `TeamMember` | Team membership | Association object with role |
| `Project` | Work project | Belongs to team |
| `Task` | Work item | Dependencies, status, priority |
| `TaskDependency` | Task dependency | DAG (no cycles) |
| `Tag` | Task tag | Categorization |
| `Comment` | Task comment | Collaboration |

### Services

**TeamService**
- `create_team()` - New team with owner
- `add_member()` - Add with permission check
- `remove_member()` - Remove with validation
- `check_permission()` - Role-based access control

**ProjectService**
- `create_project()` - New project (team members only)
- `get_team_projects()` - List team's projects

**TaskService**
- `create_task()` - New task
- `add_dependency()` - Create dependency (with cycle detection!)
- `update_status()` - Change status (validates dependencies)
- `get_blocking_tasks()` - Find incomplete dependencies
- `get_dependent_tasks()` - Find tasks that depend on this
- `assign_task()` - Assign to team member
- `add_tag()` - Categorize task
- `get_user_tasks()` - Query user's tasks
- `get_overdue_tasks()` - Find overdue tasks

### Dependency Graph (DAG)

```
     ┌─────────┐
     │ Design  │
     └────┬────┘
          │
     ┌────┴────┐
     │         │
┌────▼────┐ ┌─▼────────┐
│Frontend │ │ Backend  │
└────┬────┘ └─┬────────┘
     │        │
     └───┬────┘
         │
    ┌────▼────┐
    │ Deploy  │
    └─────────┘
```

**Validation:**
- ❌ Cannot start Frontend until Design is done
- ❌ Cannot start Deploy until Frontend AND Backend are done
- ❌ Cannot create circular dependency (e.g., Design depends on Deploy)

### Running the Demo

```bash
cd project_04_task_management/solution
python demo.py
```

### What You'll See

1. ✅ Team creation and member management
2. ✅ Permission checking (role-based)
3. ✅ Project and task creation
4. ✅ Task dependencies with cycle detection
5. ✅ Workflow validation (can't start blocked tasks)
6. ✅ Complex queries (user tasks, overdue)
7. ✅ Tags and comments

---

## Running the Solutions

### Prerequisites

```bash
# Install dependencies
pip install sqlalchemy

# Or from the project root
pip install -r requirements.txt
```

### Running Individual Projects

Each project has a standalone demo:

```bash
# Project 1: E-commerce
cd project_01_ecommerce/solution
python demo.py

# Project 2: Blog
cd project_02_blog/solution
python demo.py

# Project 3: Banking
cd project_03_banking/solution
python demo.py

# Project 4: Task Management
cd project_04_task_management/solution
python demo.py
```

### Database Files

Each demo creates its own SQLite database:
- `ecommerce_demo.db`
- `blog_demo.db`
- `banking_demo.db`
- `task_management_demo.db`

You can inspect these with any SQLite browser.

---

## Key Learning Outcomes

### From Project 1 (E-commerce)

🎓 **You learned:**
- Complex relationship modeling (One-to-Many, Many-to-Many)
- Shopping cart state management
- Atomic order processing
- Inventory management with locking
- Transaction rollback on errors
- Audit trail with historical prices

### From Project 2 (Blog)

🎓 **You learned:**
- Self-referential relationships (followers, nested comments)
- Soft delete pattern
- Social features implementation
- Personalized content feeds
- Complex Many-to-Many with association data
- Content management best practices

### From Project 3 (Banking)

🎓 **You learned:**
- **PERFECT ACID compliance**
- Pessimistic locking (SELECT FOR UPDATE)
- Deadlock prevention (ordered locking)
- Atomic multi-account operations
- Immutable audit trail
- Version control for optimistic locking
- Financial transaction reversal

**This is THE project that demonstrates ACID!**

### From Project 4 (Task Management)

🎓 **You learned:**
- Role-based access control
- DAG (Directed Acyclic Graph) for dependencies
- Cycle detection algorithms
- Complex permission checking
- Association objects with additional data
- Rich querying patterns
- Collaborative features

---

## Comparing the Projects

| Feature | E-commerce | Blog | Banking | Task Mgmt |
|---------|-----------|------|---------|-----------|
| **ACID Focus** | Medium | Low | **HIGHEST** | Medium |
| **Relationships** | Complex | Very Complex | Simple | **Most Complex** |
| **Locking** | Basic | None | **Pessimistic** | None |
| **Permissions** | Basic | None | None | **Role-based** |
| **Audit Trail** | Medium | Soft Delete | **Complete** | Medium |
| **Best For Learning** | Inventory | Social | **ACID** | **DAG/Permissions** |

---

## Next Steps

### After Completing All Solutions

1. **Modify and Extend**
   - Add new features to each project
   - Combine concepts from multiple projects
   - Add API endpoints (Flask/FastAPI)

2. **Optimize Performance**
   - Add database indexes
   - Implement caching
   - Optimize N+1 queries

3. **Add Tests**
   - Unit tests for services
   - Integration tests for workflows
   - Test ACID properties

4. **Deploy**
   - Switch from SQLite to PostgreSQL
   - Add connection pooling
   - Implement migrations with Alembic

---

## Tips for Studying the Solutions

### 1. Read in This Order

For each project:
1. Read `models.py` first (understand the data)
2. Then `services.py` (understand the logic)
3. Finally `demo.py` (see it in action)

### 2. Focus Areas by Project

**Project 1:** Study `OrderService.create_order_from_cart()` - Perfect atomic operation

**Project 2:** Study self-referential relationships in `User` and `Comment` models

**Project 3:** Study `TransactionService.transfer()` - THE BEST EXAMPLE OF ACID

**Project 4:** Study `TaskService.add_dependency()` - Cycle detection algorithm

### 3. Experiment

- Modify the demos to try different scenarios
- Break things intentionally (remove locks, validations)
- Add new features
- Combine concepts

### 4. Compare Approaches

- How does locking differ between projects?
- How are relationships modeled differently?
- How is validation handled?
- How are errors managed?

---

## Summary

These four projects demonstrate **production-ready** patterns for:

✅ Complex relationship modeling  
✅ ACID-compliant transactions  
✅ Business logic separation  
✅ Error handling  
✅ Security and permissions  
✅ Audit trails  
✅ Scalable architecture  

**You now have 4 complete, working systems to study and build upon!**

---

## Questions?

If you have questions about the solutions:

1. Read the code comments (extensively documented)
2. Run the demos and observe the output
3. Experiment by modifying the code
4. Review the relevant course session materials

**Happy Learning!** 🎓

