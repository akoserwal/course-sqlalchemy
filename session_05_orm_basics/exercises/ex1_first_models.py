"""
Exercise 1: Creating Your First Models
Duration: 25 minutes
Difficulty: Easy-Medium

OBJECTIVE:
Define ORM models using Declarative Base for a blog application.

TASKS:
1. Create User model
2. Create Post model
3. Create Comment model
4. Add proper constraints
5. Test CRUD operations
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, Session, relationship
from datetime import datetime

Base = declarative_base()

#TODO: Define your models here

class User(Base):
    """User model - complete this"""
    __tablename__ = 'users'
    
    # TODO: Add columns:
    # - id: Integer, primary key
    # - username: String(50), unique, not null
    # - email: String(100), unique, not null
    # - password_hash: String(255), not null
    # - is_active: Boolean, default True
    # - created_at: DateTime, default now
    
    def __repr__(self):
        return f"<User(username='{self.username}')>"


class Post(Base):
    """Blog post model - complete this"""
    __tablename__ = 'posts'
    
    # TODO: Add columns:
    # - id: Integer, primary key
    # - title: String(200), not null
    # - slug: String(200), unique, not null
    # - content: Text, not null
    # - author_id: Integer, ForeignKey('users.id'), not null
    # - is_published: Boolean, default False
    # - created_at: DateTime, default now
    # - updated_at: DateTime, onupdate now
    
    def __repr__(self):
        return f"<Post(title='{self.title}')>"


# TODO: Create Comment model
# Columns needed:
# - id, post_id (FK to posts), author_id (FK to users)
# - content (Text), created_at


# Setup
engine = create_engine('sqlite:///blog.db', echo=True)
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)


def test_create_users():
    """Test creating users"""
    print("\n" + "=" * 60)
    print("Test: Creating Users")
    print("=" * 60)
    
    with Session(engine) as session:
        # TODO: Create 3 users
        # user1 = User(username='alice', email='alice@example.com', password_hash='hash1')
        # session.add(user1)
        # ... add more users
        # session.commit()
        
        # TODO: Query and print all users
        pass


def test_create_posts():
    """Test creating posts"""
    print("\n" + "=" * 60)
    print("Test: Creating Posts")
    print("=" * 60)
    
    with Session(engine) as session:
        # TODO: Get a user
        # user = session.query(User).first()
        
        # TODO: Create posts for that user
        # post = Post(
        #     title='My First Post',
        #     slug='my-first-post',
        #     content='This is the content...',
        #     author_id=user.id,
        #     is_published=True
        # )
        # session.add(post)
        # session.commit()
        pass


def test_query_operations():
    """Test various query operations"""
    print("\n" + "=" * 60)
    print("Test: Query Operations")
    print("=" * 60)
    
    with Session(engine) as session:
        # TODO: Get user by ID
        # user = session.get(User, 1)
        
        # TODO: Find user by username
        # user = session.query(User).filter_by(username='alice').first()
        
        # TODO: Get all published posts
        # posts = session.query(Post).filter_by(is_published=True).all()
        
        # TODO: Count total users
        # count = session.query(User).count()
        pass


def test_update_operations():
    """Test updating records"""
    print("\n" + "=" * 60)
    print("Test: Update Operations")
    print("=" * 60)
    
    with Session(engine) as session:
        # TODO: Load a user and update email
        # user = session.get(User, 1)
        # user.email = 'newemail@example.com'
        # session.commit()
        
        # TODO: Publish all unpublished posts
        # session.query(Post).filter_by(is_published=False).update({'is_published': True})
        # session.commit()
        pass


def test_delete_operations():
    """Test deleting records"""
    print("\n" + "=" * 60)
    print("Test: Delete Operations")
    print("=" * 60)
    
    with Session(engine) as session:
        # TODO: Delete a specific post
        # post = session.get(Post, 1)
        # session.delete(post)
        # session.commit()
        
        # TODO: Delete all inactive users
        # session.query(User).filter_by(is_active=False).delete()
        # session.commit()
        pass


def main():
    print("=" * 60)
    print("Exercise 1: Creating Your First Models")
    print("=" * 60)
    
    test_create_users()
    test_create_posts()
    test_query_operations()
    test_update_operations()
    test_delete_operations()


if __name__ == "__main__":
    main()

