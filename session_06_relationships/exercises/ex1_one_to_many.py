"""
Exercise 1: One-to-Many Relationships
Duration: 20 minutes
Difficulty: Medium

OBJECTIVE:
Master one-to-many relationships by building a blog with posts and comments.

TASKS:
1. Define models with one-to-many relationships
2. Create and associate objects
3. Query using relationships
4. Understand lazy loading
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, Session, relationship, joinedload
from datetime import datetime

Base = declarative_base()

# TODO: Define your models

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True)
    
    # TODO: Add relationship to posts
    # posts = relationship('Post', back_populates='author')
    # TODO: Add relationship to comments
    # comments = relationship('Comment', back_populates='author')

class Post(Base):
    __tablename__ = 'posts'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    content = Column(Text)
    author_id = Column(Integer, ForeignKey('users.id'))
    
    # TODO: Add relationships
    # author = relationship('User', back_populates='posts')
    # comments = relationship('Comment', back_populates='post')

# TODO: Define Comment model with relationships to User and Post

# Setup
engine = create_engine('sqlite:///blog.db', echo=False)
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

def create_sample_data():
    """Create sample blog data"""
    with Session(engine) as session:
        # TODO: Create users
        # alice = User(username='alice')
        # bob = User(username='bob')
        
        # TODO: Create posts
        # post1 = Post(title='First Post', content='Hello World', author=alice)
        # post2 = Post(title='Second Post', content='More content', author=alice)
        
        # TODO: Create comments
        # comment1 = Comment(content='Great post!', author=bob, post=post1)
        
        # TODO: Add and commit
        pass

def test_lazy_loading():
    """Demonstrate lazy loading (N+1 problem)"""
    print("\n" + "=" * 60)
    print("Lazy Loading (N+1 Problem)")
    print("=" * 60)
    
    with Session(engine) as session:
        # TODO: Query users (will cause N+1)
        # users = session.query(User).all()
        # for user in users:
        #     print(f"{user.username} has {len(user.posts)} posts")
        pass

def test_eager_loading():
    """Fix N+1 with eager loading"""
    print("\n" + "=" * 60)
    print("Eager Loading (Fixed)")
    print("=" * 60)
    
    with Session(engine) as session:
        # TODO: Use joinedload
        # users = session.query(User).options(joinedload(User.posts)).all()
        # for user in users:
        #     print(f"{user.username} has {len(user.posts)} posts")
        pass

def main():
    create_sample_data()
    test_lazy_loading()
    test_eager_loading()

if __name__ == "__main__":
    main()

