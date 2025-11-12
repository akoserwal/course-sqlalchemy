# Comprehensive Alembic Guide

## 🎯 What is Alembic?

**Alembic** is SQLAlchemy's database migration tool. It allows you to:
- Version control your database schema
- Track changes over time
- Upgrade/downgrade between versions
- Work collaboratively on schema changes
- Deploy schema changes safely

Think of it as **Git for your database schema**.

---

## 🚀 Quick Start

### Installation
```bash
pip install alembic
```

### Initialize Alembic
```bash
# In your project root
alembic init alembic

# This creates:
# alembic/
#   ├── versions/  (migration scripts)
#   ├── env.py     (environment configuration)
#   └── script.py.mako  (template for new migrations)
# alembic.ini  (configuration file)
```

### Configure Database URL
Edit `alembic.ini`:
```ini
# Replace this:
sqlalchemy.url = driver://user:pass@localhost/dbname

# With your database URL:
sqlalchemy.url = postgresql://user:pass@localhost/mydb
# Or use environment variables (recommended):
# sqlalchemy.url = ${DATABASE_URL}
```

---

## 📝 Creating Migrations

### Auto-Generate Migration (Recommended)
```bash
# Alembic compares your models to database and generates migration
alembic revision --autogenerate -m "Add user table"

# Creates: alembic/versions/xxxx_add_user_table.py
```

**Generated Migration:**
```python
def upgrade():
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(50), nullable=True),
        sa.Column('email', sa.String(100), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade():
    op.drop_table('users')
```

### Manual Migration
```bash
# Create empty migration for custom SQL
alembic revision -m "Add custom index"
```

**Manual Migration Example:**
```python
def upgrade():
    op.execute("""
        CREATE INDEX CONCURRENTLY idx_users_email 
        ON users (email)
    """)

def downgrade():
    op.execute("DROP INDEX idx_users_email")
```

---

## 🔄 Running Migrations

### Upgrade to Latest
```bash
alembic upgrade head
```

### Upgrade to Specific Version
```bash
alembic upgrade ae10
```

### Downgrade
```bash
# Down one version
alembic downgrade -1

# Down to specific version
alembic downgrade ae10

# Down to base (empty database)
alembic downgrade base
```

### Check Current Version
```bash
alembic current
```

### View Migration History
```bash
alembic history --verbose
```

---

## 🛠️ Common Operations

### Adding a Column
```python
def upgrade():
    op.add_column('users', 
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )

def downgrade():
    op.drop_column('users', 'created_at')
```

### Modifying a Column
```python
def upgrade():
    # PostgreSQL
    op.alter_column('users', 'email',
                    existing_type=sa.String(100),
                    type_=sa.String(200),
                    nullable=False)

def downgrade():
    op.alter_column('users', 'email',
                    existing_type=sa.String(200),
                    type_=sa.String(100),
                    nullable=True)
```

### Adding an Index
```python
def upgrade():
    op.create_index('idx_users_email', 'users', ['email'])

def downgrade():
    op.drop_index('idx_users_email', table_name='users')
```

### Adding a Foreign Key
```python
def upgrade():
    op.create_foreign_key(
        'fk_posts_user',  # constraint name
        'posts', 'users',  # source, target
        ['user_id'], ['id']  # source col, target col
    )

def downgrade():
    op.drop_constraint('fk_posts_user', 'posts', type_='foreignkey')
```

### Creating a Table
```python
def upgrade():
    op.create_table('posts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade():
    op.drop_table('posts')
```

---

## 📊 Data Migrations

### Migrating Data Along with Schema
```python
from alembic import op
from sqlalchemy import Table, MetaData
from sqlalchemy.sql import select

def upgrade():
    # 1. Add new column
    op.add_column('users', sa.Column('full_name', sa.String(100)))
    
    # 2. Migrate data
    connection = op.get_bind()
    metadata = MetaData(bind=connection)
    users = Table('users', metadata, autoload=True)
    
    # Get all users
    results = connection.execute(select([users]))
    
    # Update each user
    for user in results:
        full_name = f"{user.first_name} {user.last_name}"
        connection.execute(
            users.update()
            .where(users.c.id == user.id)
            .values(full_name=full_name)
        )
    
    # 3. Drop old columns
    op.drop_column('users', 'first_name')
    op.drop_column('users', 'last_name')

def downgrade():
    # Reverse the process
    op.add_column('users', sa.Column('first_name', sa.String(50)))
    op.add_column('users', sa.Column('last_name', sa.String(50)))
    
    # Split full_name back
    connection = op.get_bind()
    # ... (similar data migration)
    
    op.drop_column('users', 'full_name')
```

### Batch Data Updates
```python
def upgrade():
    # Update in batches for large tables
    connection = op.get_bind()
    
    # Add new column
    op.add_column('users', sa.Column('email_verified', sa.Boolean(), default=False))
    
    # Update in batches of 1000
    batch_size = 1000
    offset = 0
    
    while True:
        result = connection.execute(f"""
            UPDATE users 
            SET email_verified = TRUE 
            WHERE email LIKE '%@verified-domain.com'
            LIMIT {batch_size} OFFSET {offset}
        """)
        
        if result.rowcount == 0:
            break
        offset += batch_size
```

---

## 🤝 Team Collaboration

### Handling Migration Conflicts

**Scenario:** Two developers create migrations simultaneously

```bash
# Developer A creates: 0001_add_users.py
# Developer B creates: 0001_add_products.py
# Conflict! Both are "0001"
```

**Solution:**
```bash
# After pulling both migrations, one developer runs:
alembic merge heads -m "Merge migrations"

# This creates a merge migration that depends on both:
# 0002_merge_migrations.py
#   depends_on = ['0001_add_users', '0001_add_products']
```

### Best Practices for Teams
1. **Always pull before creating** a new migration
2. **Run migrations frequently** (don't let them pile up)
3. **Review migrations in code review**
4. **Test migrations on staging** before production
5. **Never edit committed migrations** (create a new one)

---

## 🚀 Production Deployment

### Pre-Deployment Checklist
```bash
# 1. Backup database!
pg_dump mydb > backup_$(date +%Y%m%d).sql

# 2. Test migrations on staging
alembic upgrade head

# 3. Check for data loss
alembic upgrade head --sql > migration.sql
# Review SQL before running

# 4. Plan downtime (if needed)
# Some operations require locks
```

### Zero-Downtime Migrations

**Bad: Breaking Change**
```python
# DON'T do this in one migration!
def upgrade():
    op.drop_column('users', 'old_field')  # ⚠️ Breaks running app!
```

**Good: Multi-Step Migration**
```python
# Migration 1: Add new field
def upgrade():
    op.add_column('users', sa.Column('new_field', sa.String(100)))

# Deploy code that uses new_field (still writes to old_field)

# Migration 2: Populate new_field
def upgrade():
    op.execute("UPDATE users SET new_field = old_field")

# Deploy code that uses only new_field

# Migration 3: Remove old_field
def upgrade():
    op.drop_column('users', 'old_field')
```

### Database-Specific Considerations

**PostgreSQL:**
```python
# Use CONCURRENTLY for indexes (no locks)
op.execute("CREATE INDEX CONCURRENTLY idx_users_email ON users (email)")

# Add column with default (PostgreSQL 11+)
op.add_column('users', 
    sa.Column('active', sa.Boolean(), server_default='true')
)
```

**MySQL:**
```python
# Be careful with ALTER TABLE (locks entire table)
# Consider pt-online-schema-change for large tables
```

---

## 🧪 Testing Migrations

### Test Upgrade and Downgrade
```python
# tests/test_migrations.py
import pytest
from alembic import command
from alembic.config import Config

def test_migration_upgrade_downgrade():
    """Test that migrations can upgrade and downgrade"""
    alembic_cfg = Config("alembic.ini")
    
    # Upgrade to head
    command.upgrade(alembic_cfg, "head")
    
    # Downgrade to base
    command.downgrade(alembic_cfg, "base")
    
    # Upgrade again
    command.upgrade(alembic_cfg, "head")
```

### Test Data Preservation
```python
def test_migration_preserves_data():
    """Ensure migration doesn't lose data"""
    # Insert test data
    # Run migration
    # Verify data still exists
    pass
```

---

## 🔍 Troubleshooting

### Migration Failed Mid-Way
```bash
# Check current version
alembic current

# Manually fix database if needed
# Then stamp to the correct version
alembic stamp head
```

### Conflicting Migrations
```bash
# Show all heads
alembic heads

# Merge them
alembic merge heads -m "Merge"
```

### Reset Migrations (Development Only!)
```bash
# Drop all tables
alembic downgrade base

# Or start fresh
alembic stamp base
alembic upgrade head
```

---

## 📚 Advanced Topics

### Branching
```python
# Create branch
alembic revision -m "Feature branch" --head=head --branch-label=feature

# Merge branch
alembic merge -m "Merge feature" feature@head main@head
```

### Custom Migration Templates
Edit `alembic/script.py.mako`:
```python
"""${message}

Revision ID: ${up_revision}
Created: ${create_date}
Author: Your Name
"""

# ... rest of template
```

### Environment-Specific Migrations
```python
# alembic/env.py
import os

# Load different config per environment
if os.getenv('ENV') == 'production':
    # Production-specific settings
    pass
```

---

## 🎯 Migration Strategy

### Development
- Auto-generate migrations freely
- Squash migrations before merging to main
- Test upgrade/downgrade

### Staging
- Test all migrations
- Verify data integrity
- Measure migration time

### Production
- Backup first!
- Run during low-traffic window
- Have rollback plan
- Monitor closely

---

## 📋 Cheat Sheet

```bash
# Initialize
alembic init alembic

# Create migration
alembic revision --autogenerate -m "description"
alembic revision -m "manual migration"

# Run migrations
alembic upgrade head
alembic upgrade +1
alembic downgrade -1
alembic downgrade base

# Info
alembic current
alembic history
alembic show <revision>

# Team
alembic heads
alembic merge heads -m "merge"

# Production
alembic upgrade head --sql > migration.sql
alembic stamp head
```

---

## 💡 Best Practices Summary

1. ✅ **Always backup** before running migrations
2. ✅ **Auto-generate** when possible (catches most changes)
3. ✅ **Review generated** migrations (auto-generate isn't perfect)
4. ✅ **Test migrations** on staging first
5. ✅ **Make migrations reversible** (implement downgrade)
6. ✅ **Small, focused migrations** (easier to debug)
7. ✅ **Document complex migrations** (comments!)
8. ✅ **Never edit committed migrations** (create new one)
9. ✅ **Handle data migrations** carefully
10. ✅ **Plan for zero-downtime** in production

---

## 🚨 Common Pitfalls

❌ **Don't:**
- Edit migrations after they're committed
- Skip testing migrations
- Run untested migrations in production
- Forget to commit migration files
- Ignore downgrade methods
- Make breaking changes in one step

✅ **Do:**
- Commit migrations with code changes
- Test upgrade AND downgrade
- Review auto-generated migrations
- Back up before migrating
- Plan multi-step migrations for breaking changes
- Keep migrations small and focused

---

**Next:** See `exercises/` for hands-on practice with Alembic!

