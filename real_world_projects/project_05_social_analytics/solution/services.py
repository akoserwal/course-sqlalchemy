"""
Social Media Analytics Platform - Solution
Business Logic Services

This demonstrates:
- Feed generation (read-heavy)
- Counter management (consistency)
- Batch operations (write optimization)
- Analytics queries (aggregations)
"""

from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, func, and_, desc, text
from models import User, Post, Comment, Like, Hashtag, post_hashtags, follows
from datetime import datetime, timedelta
from typing import List, Dict
import re


class UserService:
    """User operations and social graph management"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def follow_user(self, follower_id: int, following_id: int):
        """
        Follow another user.
        
        Consistency: Update denormalized counters atomically
        """
        if follower_id == following_id:
            raise ValueError("Cannot follow yourself")
        
        follower = self.session.get(User, follower_id)
        following_user = self.session.get(User, following_id)
        
        if not follower or not following_user:
            raise ValueError("User not found")
        
        # Check if already following
        if following_user in follower.following:
            raise ValueError("Already following")
        
        # Add relationship
        follower.following.append(following_user)
        
        # Update counters (denormalized for performance)
        follower.following_count += 1
        following_user.follower_count += 1
        
        self.session.commit()
    
    def unfollow_user(self, follower_id: int, following_id: int):
        """Unfollow a user"""
        follower = self.session.get(User, follower_id)
        following_user = self.session.get(User, following_id)
        
        if not follower or not following_user:
            raise ValueError("User not found")
        
        if following_user in follower.following:
            follower.following.remove(following_user)
            
            # Update counters
            follower.following_count -= 1
            following_user.follower_count -= 1
            
            self.session.commit()
    
    def get_followers(self, user_id: int) -> List[User]:
        """Get user's followers"""
        user = self.session.get(User, user_id)
        return user.followers if user else []
    
    def get_following(self, user_id: int) -> List[User]:
        """Get users that this user follows"""
        user = self.session.get(User, user_id)
        return user.following if user else []


class PostService:
    """Post creation and management"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_post(self, user_id: int, content: str, image_url: str = None) -> Post:
        """
        Create post with automatic hashtag extraction.
        
        Consistency: Update user post_count and hashtag counters
        """
        user = self.session.get(User, user_id)
        if not user:
            raise ValueError("User not found")
        
        # Create post
        post = Post(
            user_id=user_id,
            content=content,
            image_url=image_url
        )
        
        # Extract and link hashtags
        hashtag_pattern = r'#(\w+)'
        hashtag_matches = re.findall(hashtag_pattern, content)
        
        for tag_text in set(hashtag_matches):  # Unique tags only
            # Get or create hashtag
            hashtag = self.session.query(Hashtag).filter_by(tag=tag_text.lower()).first()
            if not hashtag:
                hashtag = Hashtag(tag=tag_text.lower())
                self.session.add(hashtag)
                self.session.flush()
            
            # Link post to hashtag
            post.hashtags.append(hashtag)
            
            # Update hashtag counter
            hashtag.post_count += 1
            hashtag.recent_post_count += 1
        
        self.session.add(post)
        
        # User post count updated by event listener
        
        self.session.commit()
        return post
    
    def delete_post(self, post_id: int):
        """Soft delete a post"""
        post = self.session.get(Post, post_id)
        if not post:
            raise ValueError("Post not found")
        
        post.is_deleted = True
        
        # Update hashtag counters
        for hashtag in post.hashtags:
            hashtag.post_count = max(0, hashtag.post_count - 1)
        
        self.session.commit()


class LikeService:
    """Like operations (WRITE-HEAVY)"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def like_post(self, user_id: int, post_id: int):
        """
        Like a post.
        
        Performance: Minimal validation, denormalized counter update
        Consistency: Unique constraint prevents double-likes
        """
        # Check if already liked (prevent duplicate)
        existing = self.session.query(Like).filter_by(
            user_id=user_id,
            post_id=post_id
        ).first()
        
        if existing:
            raise ValueError("Already liked")
        
        # Create like
        like = Like(user_id=user_id, post_id=post_id)
        self.session.add(like)
        
        # Counter updated by event listener
        
        self.session.commit()
    
    def unlike_post(self, user_id: int, post_id: int):
        """Unlike a post"""
        like = self.session.query(Like).filter_by(
            user_id=user_id,
            post_id=post_id
        ).first()
        
        if like:
            self.session.delete(like)
            # Counter updated by event listener
            self.session.commit()
    
    def like_comment(self, user_id: int, comment_id: int):
        """Like a comment"""
        existing = self.session.query(Like).filter_by(
            user_id=user_id,
            comment_id=comment_id
        ).first()
        
        if existing:
            raise ValueError("Already liked")
        
        like = Like(user_id=user_id, comment_id=comment_id)
        self.session.add(like)
        self.session.commit()


class FeedService:
    """Feed generation (READ-HEAVY)"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_user_feed(self, user_id: int, limit: int = 50, offset: int = 0) -> List[Post]:
        """
        Generate personalized feed from followed users.
        
        Performance Optimizations:
        - Uses composite index (user_id, created_at)
        - Eager loads author to avoid N+1
        - Limits result set
        - Uses index-only scan where possible
        """
        user = self.session.get(User, user_id)
        if not user:
            return []
        
        # Get IDs of followed users
        following_ids = [u.id for u in user.following]
        
        if not following_ids:
            return []
        
        # Query posts from followed users
        # Uses idx_posts_user_date composite index!
        posts = self.session.query(Post)\
            .options(selectinload(Post.author))\
            .filter(
                Post.user_id.in_(following_ids),
                Post.is_deleted == False
            )\
            .order_by(desc(Post.created_at))\
            .limit(limit)\
            .offset(offset)\
            .all()
        
        return posts
    
    def get_trending_posts(self, hours: int = 24, limit: int = 50) -> List[Post]:
        """
        Get trending posts based on engagement.
        
        Performance Optimizations:
        - Uses idx_posts_trending (created_at, engagement_score)
        - Pre-calculated engagement_score
        - Time-range filter uses index
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        # Uses composite index for efficient query!
        posts = self.session.query(Post)\
            .options(selectinload(Post.author))\
            .filter(
                Post.created_at >= cutoff_time,
                Post.is_deleted == False
            )\
            .order_by(desc(Post.engagement_score))\
            .limit(limit)\
            .all()
        
        return posts
    
    def get_hashtag_feed(self, hashtag: str, limit: int = 50) -> List[Post]:
        """
        Get posts for a specific hashtag.
        
        Performance: Uses idx_ph_hashtag on post_hashtags table
        """
        # Find hashtag
        hashtag_obj = self.session.query(Hashtag).filter_by(tag=hashtag.lower()).first()
        if not hashtag_obj:
            return []
        
        # Get posts (uses association table index)
        posts = self.session.query(Post)\
            .join(post_hashtags)\
            .filter(
                post_hashtags.c.hashtag_id == hashtag_obj.id,
                Post.is_deleted == False
            )\
            .order_by(desc(Post.created_at))\
            .limit(limit)\
            .all()
        
        return posts


class AnalyticsService:
    """Analytics and reporting (READ-HEAVY)"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_user_stats(self, user_id: int) -> Dict:
        """
        Get user statistics.
        
        Performance: Uses denormalized counters (no aggregation needed!)
        """
        user = self.session.get(User, user_id)
        if not user:
            return {}
        
        return {
            'followers': user.follower_count,
            'following': user.following_count,
            'posts': user.post_count,
            'member_since': user.created_at,
            'verified': user.is_verified
        }
    
    def get_top_hashtags(self, limit: int = 10) -> List[Dict]:
        """
        Get top hashtags by post count.
        
        Performance: Uses idx_hashtags_count index
        """
        hashtags = self.session.query(Hashtag)\
            .filter(Hashtag.post_count > 0)\
            .order_by(desc(Hashtag.post_count))\
            .limit(limit)\
            .all()
        
        return [
            {'tag': f'#{h.tag}', 'posts': h.post_count}
            for h in hashtags
        ]
    
    def get_trending_hashtags(self, hours: int = 24, limit: int = 10) -> List[Dict]:
        """
        Get trending hashtags (recent activity).
        
        Performance: Uses idx_hashtags_recent index
        """
        # In production, recent_post_count would be updated periodically
        hashtags = self.session.query(Hashtag)\
            .filter(Hashtag.recent_post_count > 0)\
            .order_by(desc(Hashtag.recent_post_count))\
            .limit(limit)\
            .all()
        
        return [
            {'tag': f'#{h.tag}', 'posts_24h': h.recent_post_count}
            for h in hashtags
        ]
    
    def get_post_performance(self, post_id: int) -> Dict:
        """
        Get detailed post performance metrics.
        
        Performance: All metrics are denormalized (instant lookup!)
        """
        post = self.session.get(Post, post_id)
        if not post:
            return {}
        
        # Calculate engagement rate
        followers = post.author.follower_count
        engagement_rate = (post.like_count + post.comment_count) / max(followers, 1) * 100
        
        return {
            'likes': post.like_count,
            'comments': post.comment_count,
            'shares': post.share_count,
            'engagement_score': post.engagement_score,
            'engagement_rate': round(engagement_rate, 2),
            'created_at': post.created_at,
            'author': post.author.username,
            'author_followers': followers
        }
    
    def get_user_growth(self, user_id: int, days: int = 30) -> List[Dict]:
        """
        Get user follower growth over time.
        
        Performance: Pre-aggregated in daily_user_stats table
        """
        from models import DailyUserStats
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        stats = self.session.query(DailyUserStats)\
            .filter(
                DailyUserStats.user_id == user_id,
                DailyUserStats.date >= cutoff_date
            )\
            .order_by(DailyUserStats.date)\
            .all()
        
        return [
            {
                'date': s.date,
                'followers': s.total_followers,
                'gained': s.followers_gained,
                'lost': s.followers_lost,
                'posts': s.posts_created
            }
            for s in stats
        ]


class BatchOperationsService:
    """Batch operations for write optimization"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def bulk_create_posts(self, posts_data: List[Dict]) -> int:
        """
        Bulk create posts for high throughput.
        
        Performance: Single transaction, bulk insert
        """
        posts = [Post(**data) for data in posts_data]
        self.session.bulk_save_objects(posts)
        self.session.commit()
        return len(posts)
    
    def bulk_like_posts(self, user_id: int, post_ids: List[int]):
        """
        Bulk like multiple posts.
        
        Performance: Batch insert, single counter update per post
        """
        likes = [Like(user_id=user_id, post_id=post_id) for post_id in post_ids]
        self.session.bulk_save_objects(likes)
        
        # Update counters in batch
        self.session.execute(
            Post.__table__.update()
            .where(Post.id.in_(post_ids))
            .values(like_count=Post.like_count + 1)
        )
        
        self.session.commit()
    
    def recalculate_engagement_scores(self, batch_size: int = 1000):
        """
        Recalculate engagement scores for all posts (batch job).
        
        Performance: Process in batches to avoid memory issues
        """
        total_updated = 0
        
        while True:
            # Get batch of posts
            posts = self.session.query(Post)\
                .filter(Post.is_deleted == False)\
                .limit(batch_size)\
                .offset(total_updated)\
                .all()
            
            if not posts:
                break
            
            # Update engagement scores
            for post in posts:
                post.engagement_score = (
                    post.like_count +
                    post.comment_count * 2 +
                    post.share_count * 3
                )
            
            self.session.commit()
            total_updated += len(posts)
        
        return total_updated
    
    def cleanup_old_data(self, days: int = 90):
        """
        Archive or delete old data (maintenance job).
        
        Performance: Batch delete with proper indexing
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Soft delete old posts
        self.session.query(Post)\
            .filter(
                Post.created_at < cutoff_date,
                Post.is_deleted == False,
                Post.like_count < 10  # Low engagement
            )\
            .update({Post.is_deleted: True})
        
        self.session.commit()

