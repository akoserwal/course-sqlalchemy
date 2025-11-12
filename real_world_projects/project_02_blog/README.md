# Project 2: Blog Platform with Social Features

**Duration**: 60-90 minutes  
**Difficulty**: Medium-Advanced

## 📋 Project Overview

Create a feature-rich blogging platform with user authentication, posts, comments, tags, and social interactions. This project focuses on complex relationships and query optimization.

## 🎯 Learning Objectives

- Implement self-referential relationships (nested comments)
- Design Many-to-Many relationships (posts & tags)
- Optimize queries to avoid N+1 problems
- Implement soft deletes
- Handle polymorphic relationships (likes on posts and comments)

## 📐 Requirements

### Functional Requirements

1. **User Management**
   - User registration and profiles
   - Author profiles with bio
   - Follow/unfollow other users
   - User activity feed

2. **Blog Posts**
   - Create, edit, delete posts
   - Draft and published states
   - Rich text content
   - Featured images
   - Post scheduling
   - View counts

3. **Comments**
   - Comment on posts
   - Reply to comments (nested/threaded)
   - Edit and delete comments
   - Comment moderation

4. **Tagging System**
   - Create and assign tags
   - Tag autocomplete
   - Browse posts by tag
   - Tag popularity

5. **Social Features**
   - Like posts and comments
   - Bookmark posts
   - Share posts
   - Report inappropriate content

### Technical Requirements

1. **Query Optimization**
   - No N+1 query problems
   - Efficient eager loading
   - Pagination for large lists

2. **Data Integrity**
   - Soft deletes (don't actually delete data)
   - Maintain referential integrity
   - Prevent circular references in comments

## 🗂️ Database Schema Design

### Tables to Implement

#### 1. Users
- id (PK)
- username (unique)
- email (unique)
- password_hash
- bio
- avatar_url
- created_at
- is_active
- is_verified

#### 2. UserFollows (self-referential Many-to-Many)
- follower_id (FK to Users)
- followed_id (FK to Users)
- created_at

#### 3. Posts
- id (PK)
- author_id (FK to Users)
- title
- slug (unique)
- content (TEXT)
- excerpt
- featured_image_url
- status (DRAFT, PUBLISHED, ARCHIVED)
- published_at
- view_count
- created_at
- updated_at
- deleted_at (for soft delete)

#### 4. Comments
- id (PK)
- post_id (FK to Posts)
- author_id (FK to Users)
- parent_id (FK to Comments - for nested comments)
- content
- is_edited
- created_at
- updated_at
- deleted_at

#### 5. Tags
- id (PK)
- name (unique)
- slug (unique)
- description
- usage_count

#### 6. PostTags (Many-to-Many association)
- post_id (FK to Posts)
- tag_id (FK to Tags)

#### 7. Likes
- id (PK)
- user_id (FK to Users)
- likeable_type (POST, COMMENT)
- likeable_id (polymorphic)
- created_at

#### 8. Bookmarks
- id (PK)
- user_id (FK to Users)
- post_id (FK to Posts)
- created_at

## 💻 Implementation Tasks

### Task 1: Define Models (25 min)

Create all models with proper relationships:
- User with followers/following
- Post with author, comments, tags, likes
- Comment with self-referential parent/children
- Polymorphic likes

**File**: `models.py`

### Task 2: Implement Blog Service (20 min)

```python
class BlogService:
    def create_post(user_id, title, content, tags, status='DRAFT')
    def publish_post(post_id)
    def update_post(post_id, **updates)
    def delete_post(post_id)  # Soft delete
    def get_post_by_slug(slug)
    def get_feed(user_id, page=1)  # Posts from followed users
    def search_posts(query, tags=None)
```

**File**: `blog_service.py`

### Task 3: Implement Comment System (20 min)

```python
class CommentService:
    def add_comment(post_id, user_id, content, parent_id=None)
    def edit_comment(comment_id, content)
    def delete_comment(comment_id)  # Soft delete
    def get_comment_thread(comment_id)  # With all nested replies
    def get_post_comments(post_id)  # Organized as tree
```

**File**: `comment_service.py`

### Task 4: Implement Social Features (15 min)

```python
class SocialService:
    def follow_user(follower_id, followed_id)
    def unfollow_user(follower_id, followed_id)
    def get_followers(user_id)
    def get_following(user_id)
    def like_post(user_id, post_id)
    def unlike_post(user_id, post_id)
    def like_comment(user_id, comment_id)
    def bookmark_post(user_id, post_id)
```

**File**: `social_service.py`

### Task 5: Optimize Queries (10 min)

Review your queries and add eager loading where needed:
- Loading posts with author and tag count
- Loading comments with author (avoiding N+1)
- Loading user feed efficiently

**File**: `optimizations.py`

## 🧪 Test Scenarios

### Scenario 1: Creating and Publishing Post
```python
# Create draft post with tags
# Verify post is in DRAFT status
# Publish post
# Verify post appears in feeds
```

### Scenario 2: Nested Comments
```python
# Post has a comment
# Comment has a reply
# Reply has another reply (3 levels deep)
# Retrieve entire thread efficiently
```

### Scenario 3: User Feed
```python
# User A follows User B and User C
# User B publishes post
# User C publishes post
# User A's feed shows both posts
# User A unfollows User B
# Feed only shows User C's posts
```

### Scenario 4: Soft Deletes
```python
# Create post and comments
# Delete post (soft delete)
# Post should not appear in listings
# Post should still exist in database
# Comments should also be hidden
```

## 🚀 Starter Code

**File**: `main.py`

```python
"""
Blog Platform with Social Features
Complete this implementation following the requirements above.
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import declarative_base, relationship, Session, joinedload
from datetime import datetime
import enum

Base = declarative_base()

class PostStatus(enum.Enum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    ARCHIVED = "ARCHIVED"

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    bio = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    # TODO: Add relationships for posts, comments, followers, etc.

# TODO: Define remaining models

class BlogService:
    def __init__(self, session):
        self.session = session
    
    def create_post(self, user_id, title, content, tags=None, status='DRAFT'):
        """Create a new blog post"""
        # TODO: Implement
        pass
    
    def get_feed(self, user_id, page=1, per_page=20):
        """Get personalized feed (posts from followed users)"""
        # TODO: Implement with proper eager loading to avoid N+1
        pass

class CommentService:
    def __init__(self, session):
        self.session = session
    
    def add_comment(self, post_id, user_id, content, parent_id=None):
        """Add comment or reply"""
        # TODO: Implement
        pass
    
    def get_comment_tree(self, post_id):
        """Get all comments organized as a tree"""
        # TODO: Implement efficiently
        pass

def main():
    engine = create_engine('sqlite:///blog.db', echo=True)
    Base.metadata.create_all(engine)
    
    # TODO: Test your implementation

if __name__ == "__main__":
    main()
```

## ✅ Completion Checklist

- [ ] All models defined
- [ ] User following/followers working
- [ ] Post CRUD operations working
- [ ] Nested comments working
- [ ] Tagging system working
- [ ] Likes on posts and comments working
- [ ] Soft deletes implemented
- [ ] Queries optimized (no N+1 problems)
- [ ] User feed working
- [ ] Tests pass

## 🎓 Reflection Questions

1. How did you structure the nested comments relationship?
2. How did you handle polymorphic likes (on both posts and comments)?
3. What eager loading strategies did you use?
4. How did you implement soft deletes?
5. How would you paginate a deeply nested comment thread?

## 🌟 Extension Ideas

- Full-text search on posts
- Markdown rendering
- Image uploads
- Email notifications
- RSS feeds
- Post series/collections
- Co-authors

---

**Good luck! 🚀**

