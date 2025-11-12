"""
Blog Platform with Social Features - Solution
Business Logic Services

This demonstrates:
- Soft deletes
- Social features (follow, like)
- Feed generation
- Nested comments
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, func
from models import User, Post, Comment, Category, Tag
from datetime import datetime
from typing import List, Optional


class UserService:
    """User management and social features"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def follow_user(self, follower_id: int, following_id: int):
        """Follow another user"""
        if follower_id == following_id:
            raise ValueError("Cannot follow yourself")
        
        follower = self.session.get(User, follower_id)
        following = self.session.get(User, following_id)
        
        if not follower or not following:
            raise ValueError("User not found")
        
        if following in follower.following:
            raise ValueError("Already following this user")
        
        follower.following.append(following)
        self.session.commit()
    
    def unfollow_user(self, follower_id: int, following_id: int):
        """Unfollow a user"""
        follower = self.session.get(User, follower_id)
        following = self.session.get(User, following_id)
        
        if not follower or not following:
            raise ValueError("User not found")
        
        if following in follower.following:
            follower.following.remove(following)
            self.session.commit()
    
    def get_followers(self, user_id: int) -> List[User]:
        """Get user's followers"""
        user = self.session.get(User, user_id)
        if not user:
            raise ValueError("User not found")
        return user.followers
    
    def get_following(self, user_id: int) -> List[User]:
        """Get users that this user follows"""
        user = self.session.get(User, user_id)
        if not user:
            raise ValueError("User not found")
        return user.following
    
    def is_following(self, follower_id: int, following_id: int) -> bool:
        """Check if user follows another user"""
        follower = self.session.get(User, follower_id)
        following = self.session.get(User, following_id)
        
        if not follower or not following:
            return False
        
        return following in follower.following


class PostService:
    """Post management"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_post(
        self,
        author_id: int,
        title: str,
        content: str,
        slug: str,
        category_id: Optional[int] = None,
        tags: Optional[List[str]] = None,
        excerpt: Optional[str] = None,
        is_published: bool = False
    ) -> Post:
        """Create a new post"""
        # Create post
        post = Post(
            author_id=author_id,
            category_id=category_id,
            title=title,
            slug=slug,
            content=content,
            excerpt=excerpt,
            is_published=is_published,
            published_at=datetime.utcnow() if is_published else None
        )
        
        # Add tags
        if tags:
            for tag_name in tags:
                tag = self.session.query(Tag).filter_by(name=tag_name).first()
                if not tag:
                    tag = Tag(name=tag_name)
                    self.session.add(tag)
                post.tags.append(tag)
        
        self.session.add(post)
        self.session.commit()
        
        return post
    
    def publish_post(self, post_id: int):
        """Publish a draft post"""
        post = self.session.get(Post, post_id)
        if not post:
            raise ValueError("Post not found")
        
        if post.is_deleted:
            raise ValueError("Cannot publish deleted post")
        
        post.is_published = True
        post.published_at = datetime.utcnow()
        self.session.commit()
    
    def soft_delete_post(self, post_id: int):
        """Soft delete a post (can be restored)"""
        post = self.session.get(Post, post_id)
        if not post:
            raise ValueError("Post not found")
        
        post.is_deleted = True
        post.deleted_at = datetime.utcnow()
        self.session.commit()
    
    def restore_post(self, post_id: int):
        """Restore a soft-deleted post"""
        post = self.session.get(Post, post_id)
        if not post:
            raise ValueError("Post not found")
        
        post.is_deleted = False
        post.deleted_at = None
        self.session.commit()
    
    def like_post(self, post_id: int, user_id: int):
        """Like a post"""
        post = self.session.get(Post, post_id)
        user = self.session.get(User, user_id)
        
        if not post or not user:
            raise ValueError("Post or user not found")
        
        if post.is_deleted:
            raise ValueError("Cannot like deleted post")
        
        if user in post.liked_by:
            raise ValueError("Already liked this post")
        
        post.liked_by.append(user)
        self.session.commit()
    
    def unlike_post(self, post_id: int, user_id: int):
        """Unlike a post"""
        post = self.session.get(Post, post_id)
        user = self.session.get(User, user_id)
        
        if not post or not user:
            raise ValueError("Post or user not found")
        
        if user in post.liked_by:
            post.liked_by.remove(user)
            self.session.commit()
    
    def increment_view_count(self, post_id: int):
        """Increment post view count"""
        post = self.session.get(Post, post_id)
        if post:
            post.view_count += 1
            self.session.commit()
    
    def get_published_posts(
        self,
        limit: int = 10,
        offset: int = 0,
        category_id: Optional[int] = None,
        tag_name: Optional[str] = None
    ) -> List[Post]:
        """Get published posts with filters"""
        query = self.session.query(Post).filter(
            Post.is_published == True,
            Post.is_deleted == False
        )
        
        if category_id:
            query = query.filter(Post.category_id == category_id)
        
        if tag_name:
            query = query.join(Post.tags).filter(Tag.name == tag_name)
        
        query = query.order_by(desc(Post.published_at))
        query = query.offset(offset).limit(limit)
        
        return query.all()
    
    def get_user_feed(self, user_id: int, limit: int = 20) -> List[Post]:
        """
        Get personalized feed for user
        Shows posts from followed users
        """
        user = self.session.get(User, user_id)
        if not user:
            raise ValueError("User not found")
        
        # Get IDs of users being followed
        following_ids = [u.id for u in user.following]
        
        if not following_ids:
            # No following, show all posts
            return self.get_published_posts(limit=limit)
        
        # Get posts from followed users
        posts = self.session.query(Post).filter(
            Post.author_id.in_(following_ids),
            Post.is_published == True,
            Post.is_deleted == False
        ).order_by(desc(Post.published_at)).limit(limit).all()
        
        return posts
    
    def get_trending_posts(self, days: int = 7, limit: int = 10) -> List[Post]:
        """Get trending posts based on likes and views"""
        from datetime import timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Query with subquery for like count
        posts = self.session.query(Post).filter(
            Post.is_published == True,
            Post.is_deleted == False,
            Post.published_at >= cutoff_date
        ).order_by(
            desc(Post.view_count + func.count(Post.liked_by) * 5)  # Likes weighted more
        ).limit(limit).all()
        
        return posts


class CommentService:
    """Comment management with nested comments"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def add_comment(
        self,
        post_id: int,
        author_id: int,
        content: str,
        parent_id: Optional[int] = None
    ) -> Comment:
        """Add a comment (or reply to another comment)"""
        post = self.session.get(Post, post_id)
        if not post or post.is_deleted:
            raise ValueError("Post not found or deleted")
        
        author = self.session.get(User, author_id)
        if not author:
            raise ValueError("Author not found")
        
        # Validate parent comment if replying
        if parent_id:
            parent = self.session.get(Comment, parent_id)
            if not parent or parent.post_id != post_id:
                raise ValueError("Invalid parent comment")
            if parent.is_deleted:
                raise ValueError("Cannot reply to deleted comment")
        
        comment = Comment(
            post_id=post_id,
            author_id=author_id,
            content=content,
            parent_id=parent_id
        )
        
        self.session.add(comment)
        self.session.commit()
        
        return comment
    
    def soft_delete_comment(self, comment_id: int):
        """Soft delete a comment"""
        comment = self.session.get(Comment, comment_id)
        if not comment:
            raise ValueError("Comment not found")
        
        comment.is_deleted = True
        comment.deleted_at = datetime.utcnow()
        comment.content = "[deleted]"
        self.session.commit()
    
    def get_post_comments(self, post_id: int, include_deleted: bool = False) -> List[Comment]:
        """Get all top-level comments for a post"""
        query = self.session.query(Comment).filter(
            Comment.post_id == post_id,
            Comment.parent_id == None
        )
        
        if not include_deleted:
            query = query.filter(Comment.is_deleted == False)
        
        query = query.order_by(Comment.created_at)
        
        return query.all()
    
    def get_comment_thread(self, comment_id: int) -> List[Comment]:
        """Get a comment and all its nested replies"""
        comment = self.session.get(Comment, comment_id)
        if not comment:
            raise ValueError("Comment not found")
        
        # Recursively collect all replies
        def collect_replies(comment):
            result = [comment]
            for reply in comment.replies:
                if not reply.is_deleted:
                    result.extend(collect_replies(reply))
            return result
        
        return collect_replies(comment)

