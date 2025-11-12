"""
Exercise 4: Partial & Expression Indexes

Task: Learn advanced index types for specialized scenarios.

Time: 30 minutes
"""

from sqlalchemy import create_engine, Column, Integer, String, Boolean, Index, func, text
from sqlalchemy.orm import declarative_base, Session
import time

Base = declarative_base()


# ============================================================================
# Partial Index Example
# ============================================================================

class UserFull(Base):
    """Full index on all users"""
    __tablename__ = 'users_full'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100))
    is_active = Column(Boolean, default=True)
    
    __table_args__ = (
        Index('idx_email_full', 'email'),  # All users
    )


class UserPartial(Base):
    """Partial index on active users only"""
    __tablename__ = 'users_partial'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100))
    is_active = Column(Boolean, default=True)
    
    __table_args__ = (
        # Only index active users (90% of queries)
        Index('idx_email_active', 'email',
              postgresql_where=text("is_active = 1")),  # SQLite uses 1/0 for bool
    )


# ============================================================================
# Expression Index Example
# ============================================================================

class SearchRegular(Base):
    """Regular index"""
    __tablename__ = 'search_regular'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100), index=True)


class SearchExpression(Base):
    """Expression index on lowercase"""
    __tablename__ = 'search_expression'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(100))
    
    __table_args__ = (
        Index('idx_email_lower', func.lower(email)),
    )


# ============================================================================
# Tests
# ============================================================================

def test_partial_index():
    """Test partial index vs full index"""
    print("\n" + "=" * 60)
    print("PARTIAL INDEX TEST")
    print("=" * 60)
    
    # Create data
    for engine, model in [
        (create_engine('sqlite:///full.db'), UserFull),
        (create_engine('sqlite:///partial.db'), UserPartial)
    ]:
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        
        with Session(engine) as session:
            users = [
                model(
                    email=f'user{i}@example.com',
                    is_active=(i % 10 != 0)  # 90% active
                )
                for i in range(100000)
            ]
            session.bulk_save_objects(users)
            session.commit()
    
    print("\n✅ Data created")
    print("   90% active users, 10% inactive")
    
    print("\n💡 Insight:")
    print("   Partial index is smaller (only indexes 90% of rows)")
    print("   Faster for queries on active users")
    print("   Can't be used for inactive user queries")


def test_expression_index():
    """Test case-insensitive search"""
    print("\n" + "=" * 60)
    print("EXPRESSION INDEX TEST")
    print("=" * 60)
    
    # Regular
    engine_reg = create_engine('sqlite:///regular.db', echo=False)
    Base.metadata.drop_all(engine_reg)
    Base.metadata.create_all(engine_reg)
    
    with Session(engine_reg) as session:
        users = [SearchRegular(email=f'User{i}@Example.COM') for i in range(50000)]
        session.bulk_save_objects(users)
        session.commit()
    
    # Expression
    engine_exp = create_engine('sqlite:///expression.db', echo=False)
    Base.metadata.drop_all(engine_exp)
    Base.metadata.create_all(engine_exp)
    
    with Session(engine_exp) as session:
        users = [SearchExpression(email=f'User{i}@Example.COM') for i in range(50000)]
        session.bulk_save_objects(users)
        session.commit()
    
    # Test case-insensitive search
    print("\n🔍 Testing case-insensitive search...")
    
    with Session(engine_reg) as session:
        start = time.time()
        for _ in range(100):
            # Regular: Can't use index for LOWER()
            user = session.query(SearchRegular).filter(
                func.lower(SearchRegular.email) == 'user5000@example.com'
            ).first()
        reg_time = time.time() - start
        print(f"   Regular index: {reg_time:.3f}s (can't use index!)")
    
    with Session(engine_exp) as session:
        start = time.time()
        for _ in range(100):
            # Expression: Uses LOWER() index!
            user = session.query(SearchExpression).filter(
                func.lower(SearchExpression.email) == 'user5000@example.com'
            ).first()
        exp_time = time.time() - start
        print(f"   Expression index: {exp_time:.3f}s (uses index!)")
    
    if reg_time > exp_time:
        speedup = reg_time / exp_time
        print(f"\n   ✅ {speedup:.1f}x faster with expression index!")


# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Advanced Index Types")
    print("=" * 60)
    
    test_partial_index()
    test_expression_index()
    
    print("\n" + "=" * 60)
    print("🎓 Key Takeaways:")
    print("=" * 60)
    print("   • Partial indexes: Smaller, faster for subset queries")
    print("   • Expression indexes: Index computed values")
    print("   • Use when you have specific query patterns")

