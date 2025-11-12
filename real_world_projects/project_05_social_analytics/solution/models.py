"""
Social Media Analytics Platform - Solution
Data Models with Strategic Design

This demonstrates:
- Normalized core data with strategic denormalization
- Optimal indexing for mixed workloads
- Counter management for performance
- Time-series analytics tables
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Text, Boolean, DateTime,
    ForeignKey, Index, CheckConstraint, UniqueConstraint, event, Table
)
from sqlalchemy.orm import declarative_base, relationship, Session
from datetime import datetime

Base = declarative_base()


# ============================================================================
# Association Tables (Many-to-Many)
# ============================================================================

# User Follows (Self-referential Many-to-Many)
follows = Table(
    'follows',
    Base.metadata,
    Column('follower_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('following_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow, nullable=False),
    
    # Indexes for bidirectional queries
    Index('idx_follows_follower', 'follower_id'),
    Index('idx_follows_following', 'following_id'),
    Index('idx_follows_created', 'created_at'),  # For growth analytics
)


# Post-Hashtag Association
post_hashtags = Table(
    'post_hashtags',
    Base.metadata,
    Column('post_id', Integer, ForeignKey('posts.id', ondelete='CASCADE'), primary_key=True),
    Column('hashtag_id', Integer, ForeignKey('hashtags.id', ondelete='CASCADE'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow),
    
    # Indexes for both directions
    Index('idx_ph_post', 'post_id'),
    Index('idx_ph_hashtag', 'hashtag_id'),
)


# ============================================================================
# Core Models
# ============================================================================

class User(Base):
    """
    User model with DENORMALIZED counters for performance.
    
    Design Decision:
    - Denormalize follower/following/post counts
    - These are displayed frequently (profile page)
    - Acceptable eventual consistency
    - Updated via application logic or triggers
    """
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    bio = Column(Text)
    avatar_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # DENORMALIZED COUNTERS (for performance)
    follower_count = Column(Integer, default=0, nullable=False)
    following_count = Column(Integer, default=0, nullable=False)
    post_count = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_active_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    posts = relationship('Post', back_populates='author', cascade='all, delete-orphan')
    comments = relationship('Comment', back_populates='author', cascade='all, delete-orphan')
    likes = relationship('Like', back_populates='user', cascade='all, delete-orphan')
    
    # Self-referential: followers and following
    followers = relationship(
        'User',
        secondary=follows,
        primaryjoin=(id == follows.c.following_id),
        secondaryjoin=(id == follows.c.follower_id),
        backref='following'
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_users_username', 'username'),
        Index('idx_users_email', 'email'),
        Index('idx_users_active', 'is_active'),  # Partial index would be better
        Index('idx_users_created', 'created_at'),
        CheckConstraint('follower_count >= 0', name='non_negative_followers'),
        CheckConstraint('following_count >= 0', name='non_negative_following'),
        CheckConstraint('post_count >= 0', name='non_negative_posts'),
    )
    
    def __repr__(self):
        return f"<User(username='{self.username}', followers={self.follower_count})>"


class Hashtag(Base):
    """
    Hashtag model with DENORMALIZED post count.
    
    Design Decision:
    - Denormalize post_count for trending calculation
    - Updated asynchronously (eventual consistency OK)
    - Indexed for trending queries
    """
    __tablename__ = 'hashtags'
    
    id = Column(Integer, primary_key=True)
    tag = Column(String(100), unique=True, nullable=False)
    
    # DENORMALIZED COUNTER
    post_count = Column(Integer, default=0, nullable=False)
    
    # For trending calculation
    recent_post_count = Column(Integer, default=0)  # Last 24 hours
    last_trending_update = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    posts = relationship('Post', secondary=post_hashtags, back_populates='hashtags')
    
    # Indexes
    __table_args__ = (
        Index('idx_hashtags_tag', 'tag'),  # For lookups
        Index('idx_hashtags_count', 'post_count'),  # For trending
        Index('idx_hashtags_recent', 'recent_post_count'),  # For 24hr trending
        CheckConstraint('post_count >= 0', name='non_negative_post_count'),
    )
    
    def __repr__(self):
        return f"<Hashtag(tag='#{self.tag}', posts={self.post_count})>"


class Post(Base):
    """
    Post model with STRATEGIC INDEXING and DENORMALIZATION.
    
    Design Decision:
    - Denormalize like_count and comment_count (displayed frequently)
    - Composite index (user_id, created_at) for user timeline
    - Index on created_at for trending queries
    - Index on like_count for top posts
    
    Read vs Write:
    - Write: Moderate (10K posts/min)
    - Read: Heavy (feed generation, trending)
    - Strategy: Denormalize counters, strategic indexes
    """
    __tablename__ = 'posts'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    content = Column(Text, nullable=False)
    image_url = Column(String(500))
    
    # DENORMALIZED COUNTERS
    like_count = Column(Integer, default=0, nullable=False)
    comment_count = Column(Integer, default=0, nullable=False)
    share_count = Column(Integer, default=0, nullable=False)
    
    # Engagement score (calculated periodically)
    engagement_score = Column(Integer, default=0)  # likes + comments*2 + shares*3
    
    # Metadata
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    author = relationship('User', back_populates='posts')
    comments = relationship('Comment', back_populates='post', cascade='all, delete-orphan')
    likes = relationship('Like', back_populates='post', cascade='all, delete-orphan')
    hashtags = relationship('Hashtag', secondary=post_hashtags, back_populates='posts')
    
    # STRATEGIC INDEXES
    __table_args__ = (
        # User timeline: Get user's posts sorted by date
        Index('idx_posts_user_date', 'user_id', 'created_at'),
        
        # Trending posts: Recent posts sorted by engagement
        Index('idx_posts_trending', 'created_at', 'engagement_score'),
        
        # Top posts: Sorted by likes
        Index('idx_posts_popular', 'like_count', 'created_at'),
        
        # Active posts only (partial index would be better)
        Index('idx_posts_active', 'is_deleted', 'created_at'),
        
        CheckConstraint('like_count >= 0', name='non_negative_likes'),
        CheckConstraint('comment_count >= 0', name='non_negative_comments'),
    )
    
    def __repr__(self):
        return f"<Post(id={self.id}, likes={self.like_count}, comments={self.comment_count})>"


class Comment(Base):
    """
    Comment model - MINIMAL INDEXES (write-heavy).
    
    Design Decision:
    - Write-heavy (50K comments/min)
    - Only index foreign keys
    - Denormalize like_count
    """
    __tablename__ = 'comments'
    
    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, ForeignKey('posts.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    parent_id = Column(Integer, ForeignKey('comments.id'))  # For nested comments
    
    content = Column(Text, nullable=False)
    
    # DENORMALIZED COUNTER
    like_count = Column(Integer, default=0, nullable=False)
    
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    post = relationship('Post', back_populates='comments')
    author = relationship('User', back_populates='comments')
    parent = relationship('Comment', remote_side=[id], backref='replies')
    likes = relationship('Like', back_populates='comment', cascade='all, delete-orphan')
    
    # MINIMAL INDEXES (write-heavy table)
    __table_args__ = (
        Index('idx_comments_post', 'post_id'),  # Essential for displaying comments
        Index('idx_comments_user', 'user_id'),  # For user's comment history
        # No index on created_at (write-heavy, rarely sorted)
    )
    
    def __repr__(self):
        return f"<Comment(id={self.id}, post_id={self.post_id})>"


class Like(Base):
    """
    Like model - HIGHLY WRITE-HEAVY.
    
    Design Decision:
    - Extreme write volume (50K likes/min)
    - MINIMAL indexes (only unique constraint)
    - No denormalization here
    - Updates denormalized counters in Post/Comment
    """
    __tablename__ = 'likes'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    post_id = Column(Integer, ForeignKey('posts.id'))
    comment_id = Column(Integer, ForeignKey('comments.id'))
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship('User', back_populates='likes')
    post = relationship('Post', back_populates='likes')
    comment = relationship('Comment', back_populates='likes')
    
    # MINIMAL INDEXES
    __table_args__ = (
        # Unique constraint (also creates index)
        UniqueConstraint('user_id', 'post_id', name='unique_user_post_like'),
        UniqueConstraint('user_id', 'comment_id', name='unique_user_comment_like'),
        
        # Check: Must like either post or comment, not both
        CheckConstraint(
            '(post_id IS NOT NULL AND comment_id IS NULL) OR '
            '(post_id IS NULL AND comment_id IS NOT NULL)',
            name='like_target'
        ),
    )
    
    def __repr__(self):
        target = f"post_{self.post_id}" if self.post_id else f"comment_{self.comment_id}"
        return f"<Like(user={self.user_id}, {target})>"


# ============================================================================
# Analytics Tables (Time-Series Data)
# ============================================================================

class DailyUserStats(Base):
    """
    Pre-aggregated daily user statistics.
    
    Design Decision:
    - Analytics are read-heavy
    - Pre-aggregate to avoid scanning entire tables
    - Updated via batch job (nightly)
    - Indexed for time-range queries
    """
    __tablename__ = 'daily_user_stats'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    date = Column(DateTime, nullable=False)
    
    # Daily metrics
    posts_created = Column(Integer, default=0)
    comments_made = Column(Integer, default=0)
    likes_given = Column(Integer, default=0)
    followers_gained = Column(Integer, default=0)
    followers_lost = Column(Integer, default=0)
    
    # Running totals
    total_followers = Column(Integer, default=0)
    total_following = Column(Integer, default=0)
    total_posts = Column(Integer, default=0)
    
    __table_args__ = (
        UniqueConstraint('user_id', 'date', name='unique_user_date'),
        Index('idx_daily_user', 'user_id', 'date'),
        Index('idx_daily_date', 'date'),
    )


class DailyHashtagStats(Base):
    """Daily hashtag statistics for trending analysis"""
    __tablename__ = 'daily_hashtag_stats'
    
    id = Column(Integer, primary_key=True)
    hashtag_id = Column(Integer, ForeignKey('hashtags.id'), nullable=False)
    date = Column(DateTime, nullable=False)
    
    posts_count = Column(Integer, default=0)
    total_likes = Column(Integer, default=0)
    total_comments = Column(Integer, default=0)
    
    __table_args__ = (
        UniqueConstraint('hashtag_id', 'date', name='unique_hashtag_date'),
        Index('idx_daily_hashtag', 'hashtag_id', 'date'),
        Index('idx_daily_trending', 'date', 'posts_count'),
    )


# ============================================================================
# Database Setup
# ============================================================================

def create_database(database_url='sqlite:///social_analytics.db'):
    """Create database and all tables"""
    engine = create_engine(database_url, echo=True)
    Base.metadata.create_all(engine)
    return engine


# ============================================================================
# Counter Update Events (Maintain Denormalized Counters)
# ============================================================================

@event.listens_for(Post, 'after_insert')
def increment_user_post_count(mapper, connection, target):
    """Increment user's post count when post is created"""
    connection.execute(
        User.__table__.update()
        .where(User.id == target.user_id)
        .values(post_count=User.post_count + 1)
    )


@event.listens_for(Post, 'after_delete')
def decrement_user_post_count(mapper, connection, target):
    """Decrement user's post count when post is deleted"""
    connection.execute(
        User.__table__.update()
        .where(User.id == target.user_id)
        .values(post_count=User.post_count - 1)
    )


@event.listens_for(Like, 'after_insert')
def increment_like_count(mapper, connection, target):
    """Increment like count on post or comment"""
    if target.post_id:
        connection.execute(
            Post.__table__.update()
            .where(Post.id == target.post_id)
            .values(like_count=Post.like_count + 1)
        )
    elif target.comment_id:
        connection.execute(
            Comment.__table__.update()
            .where(Comment.id == target.comment_id)
            .values(like_count=Comment.like_count + 1)
        )


@event.listens_for(Like, 'after_delete')
def decrement_like_count(mapper, connection, target):
    """Decrement like count on post or comment"""
    if target.post_id:
        connection.execute(
            Post.__table__.update()
            .where(Post.id == target.post_id)
            .values(like_count=Post.like_count - 1)
        )
    elif target.comment_id:
        connection.execute(
            Comment.__table__.update()
            .where(Comment.id == target.comment_id)
            .values(like_count=Comment.like_count - 1)
        )


if __name__ == "__main__":
    engine = create_database()
    print("\n✅ Database created successfully!")
    print("\nTables created:")
    for table_name in Base.metadata.tables.keys():
        print(f"  - {table_name}")
    
    print("\n📊 Design Summary:")
    print("  • Denormalized counters for performance")
    print("  • Strategic indexes for mixed workloads")
    print("  • Minimal indexes on write-heavy tables")
    print("  • Pre-aggregated analytics tables")
    print("  • Automatic counter updates via events")

