"""
Blog Platform with Social Features - Solution
Models Definition

This demonstrates:
- Self-referential relationships (comments, followers)
- Many-to-Many relationships (tags, likes)
- Soft deletes
- Timestamps and versioning
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Text, Boolean,
    DateTime, ForeignKey, Table, UniqueConstraint, Index
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()


# Association tables for Many-to-Many relationships
post_tags = Table(
    'post_tags',
    Base.metadata,
    Column('post_id', Integer, ForeignKey('posts.id', ondelete='CASCADE'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id', ondelete='CASCADE'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow)
)

post_likes = Table(
    'post_likes',
    Base.metadata,
    Column('post_id', Integer, ForeignKey('posts.id', ondelete='CASCADE'), primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow),
    Index('idx_post_likes_user', 'user_id'),
    Index('idx_post_likes_post', 'post_id')
)

user_followers = Table(
    'user_followers',
    Base.metadata,
    Column('follower_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('following_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow),
    Index('idx_followers_follower', 'follower_id'),
    Index('idx_followers_following', 'following_id')
)


class User(Base):
    """User model with social features"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    bio = Column(Text)
    avatar_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    posts = relationship('Post', back_populates='author', cascade='all, delete-orphan')
    comments = relationship('Comment', back_populates='author', cascade='all, delete-orphan')
    
    # Self-referential: followers/following
    followers = relationship(
        'User',
        secondary=user_followers,
        primaryjoin=(id == user_followers.c.following_id),
        secondaryjoin=(id == user_followers.c.follower_id),
        backref='following'
    )
    
    # Liked posts
    liked_posts = relationship(
        'Post',
        secondary=post_likes,
        back_populates='liked_by'
    )
    
    @property
    def follower_count(self):
        return len(self.followers)
    
    @property
    def following_count(self):
        return len(self.following)
    
    def __repr__(self):
        return f"<User(username='{self.username}', posts={len(self.posts)})>"


class Category(Base):
    """Post category"""
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    slug = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(200))
    
    # Relationships
    posts = relationship('Post', back_populates='category')
    
    def __repr__(self):
        return f"<Category(name='{self.name}')>"


class Tag(Base):
    """Post tag"""
    __tablename__ = 'tags'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(30), unique=True, nullable=False, index=True)
    
    # Relationships
    posts = relationship(
        'Post',
        secondary=post_tags,
        back_populates='tags'
    )
    
    def __repr__(self):
        return f"<Tag(name='{self.name}')>"


class Post(Base):
    """Blog post with soft delete"""
    __tablename__ = 'posts'
    
    id = Column(Integer, primary_key=True)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    category_id = Column(Integer, ForeignKey('categories.id'))
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    content = Column(Text, nullable=False)
    excerpt = Column(String(500))
    featured_image = Column(String(500))
    is_published = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)  # Soft delete
    view_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = Column(DateTime)
    deleted_at = Column(DateTime)
    
    # Relationships
    author = relationship('User', back_populates='posts')
    category = relationship('Category', back_populates='posts')
    comments = relationship('Comment', back_populates='post', cascade='all, delete-orphan')
    
    # Many-to-Many
    tags = relationship(
        'Tag',
        secondary=post_tags,
        back_populates='posts'
    )
    
    liked_by = relationship(
        'User',
        secondary=post_likes,
        back_populates='liked_posts'
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_post_author', 'author_id'),
        Index('idx_post_category', 'category_id'),
        Index('idx_post_published', 'is_published', 'created_at'),
        Index('idx_post_deleted', 'is_deleted'),
    )
    
    @property
    def like_count(self):
        return len(self.liked_by)
    
    @property
    def comment_count(self):
        return len([c for c in self.comments if not c.is_deleted])
    
    def __repr__(self):
        return f"<Post(title='{self.title}', author='{self.author.username}')>"


class Comment(Base):
    """Nested comments with soft delete"""
    __tablename__ = 'comments'
    
    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, ForeignKey('posts.id'), nullable=False)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    parent_id = Column(Integer, ForeignKey('comments.id'))  # Self-referential for nested comments
    content = Column(Text, nullable=False)
    is_deleted = Column(Boolean, default=False)  # Soft delete
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime)
    
    # Relationships
    post = relationship('Post', back_populates='comments')
    author = relationship('User', back_populates='comments')
    
    # Self-referential for nested comments
    parent = relationship('Comment', remote_side=[id], backref='replies')
    
    # Indexes
    __table_args__ = (
        Index('idx_comment_post', 'post_id'),
        Index('idx_comment_author', 'author_id'),
        Index('idx_comment_parent', 'parent_id'),
    )
    
    def __repr__(self):
        return f"<Comment(author='{self.author.username}', post_id={self.post_id})>"


# Database setup
def create_database(database_url='sqlite:///blog.db'):
    """Create database and all tables"""
    engine = create_engine(database_url, echo=True)
    Base.metadata.create_all(engine)
    return engine


if __name__ == "__main__":
    engine = create_database()
    print("\n✅ Database created successfully!")
    print("\nTables created:")
    for table_name in Base.metadata.tables.keys():
        print(f"  - {table_name}")

