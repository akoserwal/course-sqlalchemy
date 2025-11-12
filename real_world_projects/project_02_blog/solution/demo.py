"""
Blog Platform with Social Features - Solution Demo

Demonstrates:
- Social features (follow, like)
- Soft deletes
- Nested comments
- Feed generation
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models import Base, User, Post, Comment, Category, Tag
from services import UserService, PostService, CommentService


def setup_test_data(session: Session):
    """Create test data"""
    print("\n📦 Setting up test data...")
    
    # Create users
    users = [
        User(username='alice', email='alice@blog.com', password_hash='hash1', bio='Tech writer'),
        User(username='bob', email='bob@blog.com', password_hash='hash2', bio='Developer'),
        User(username='carol', email='carol@blog.com', password_hash='hash3', bio='Designer'),
    ]
    session.add_all(users)
    
    # Create categories
    categories = [
        Category(name='Technology', slug='technology', description='Tech articles'),
        Category(name='Design', slug='design', description='Design articles'),
        Category(name='Tutorial', slug='tutorial', description='How-to guides'),
    ]
    session.add_all(categories)
    
    # Create tags
    tags = [
        Tag(name='python'), Tag(name='sqlalchemy'), 
        Tag(name='database'), Tag(name='orm')
    ]
    session.add_all(tags)
    
    session.commit()
    
    print("✅ Test data created:")
    print(f"   - {len(users)} users")
    print(f"   - {len(categories)} categories")
    print(f"   - {len(tags)} tags")


def demo_social_features(session: Session):
    """Demonstrate follow/unfollow"""
    print("\n" + "=" * 60)
    print("Demo: Social Features")
    print("=" * 60)
    
    user_service = UserService(session)
    
    alice = session.query(User).filter_by(username='alice').first()
    bob = session.query(User).filter_by(username='bob').first()
    carol = session.query(User).filter_by(username='carol').first()
    
    print(f"\n👥 Social network:")
    
    # Alice follows Bob and Carol
    print(f"\n➕ Alice follows Bob")
    user_service.follow_user(alice.id, bob.id)
    
    print(f"➕ Alice follows Carol")
    user_service.follow_user(alice.id, carol.id)
    
    # Bob follows Alice
    print(f"➕ Bob follows Alice")
    user_service.follow_user(bob.id, alice.id)
    
    # Refresh to see updated relationships
    session.refresh(alice)
    session.refresh(bob)
    
    print(f"\n📊 Results:")
    print(f"   Alice: following={alice.following_count}, followers={alice.follower_count}")
    print(f"   Bob: following={bob.following_count}, followers={bob.follower_count}")
    print(f"   Carol: following={carol.following_count}, followers={carol.follower_count}")
    
    print(f"\n✅ Alice is following:")
    for user in alice.following:
        print(f"      - {user.username}")


def demo_post_creation_and_likes(session: Session):
    """Demonstrate post creation and likes"""
    print("\n" + "=" * 60)
    print("Demo: Post Creation & Likes")
    print("=" * 60)
    
    post_service = PostService(session)
    
    alice = session.query(User).filter_by(username='alice').first()
    bob = session.query(User).filter_by(username='bob').first()
    carol = session.query(User).filter_by(username='carol').first()
    
    tech_category = session.query(Category).filter_by(slug='technology').first()
    
    # Create posts
    print(f"\n📝 Creating posts...")
    
    post1 = post_service.create_post(
        author_id=alice.id,
        title='Introduction to SQLAlchemy',
        slug='intro-to-sqlalchemy',
        content='SQLAlchemy is a powerful ORM...',
        excerpt='Learn SQLAlchemy basics',
        category_id=tech_category.id,
        tags=['python', 'sqlalchemy', 'orm'],
        is_published=True
    )
    print(f"   ✅ Post created: '{post1.title}'")
    
    post2 = post_service.create_post(
        author_id=bob.id,
        title='Database Design Best Practices',
        slug='database-design-best-practices',
        content='Good database design is crucial...',
        excerpt='Learn database design',
        category_id=tech_category.id,
        tags=['database', 'orm'],
        is_published=True
    )
    print(f"   ✅ Post created: '{post2.title}'")
    
    # Likes
    print(f"\n❤️  Likes:")
    
    post_service.like_post(post1.id, bob.id)
    print(f"   Bob liked Alice's post")
    
    post_service.like_post(post1.id, carol.id)
    print(f"   Carol liked Alice's post")
    
    post_service.like_post(post2.id, alice.id)
    print(f"   Alice liked Bob's post")
    
    # View counts
    post_service.increment_view_count(post1.id)
    post_service.increment_view_count(post1.id)
    post_service.increment_view_count(post2.id)
    
    session.refresh(post1)
    session.refresh(post2)
    
    print(f"\n📊 Post stats:")
    print(f"   '{post1.title}':")
    print(f"      - Likes: {post1.like_count}")
    print(f"      - Views: {post1.view_count}")
    print(f"      - Tags: {', '.join(t.name for t in post1.tags)}")
    
    print(f"   '{post2.title}':")
    print(f"      - Likes: {post2.like_count}")
    print(f"      - Views: {post2.view_count}")


def demo_nested_comments(session: Session):
    """Demonstrate nested comment threads"""
    print("\n" + "=" * 60)
    print("Demo: Nested Comments")
    print("=" * 60)
    
    comment_service = CommentService(session)
    
    alice = session.query(User).filter_by(username='alice').first()
    bob = session.query(User).filter_by(username='bob').first()
    carol = session.query(User).filter_by(username='carol').first()
    
    post = session.query(Post).first()
    
    print(f"\n💬 Adding comments to: '{post.title}'")
    
    # Top-level comment
    comment1 = comment_service.add_comment(
        post_id=post.id,
        author_id=bob.id,
        content="Great article!"
    )
    print(f"   Bob: 'Great article!'")
    
    # Reply to comment
    comment2 = comment_service.add_comment(
        post_id=post.id,
        author_id=alice.id,
        content="Thanks Bob!",
        parent_id=comment1.id
    )
    print(f"      └─ Alice: 'Thanks Bob!'")
    
    # Another reply
    comment3 = comment_service.add_comment(
        post_id=post.id,
        author_id=carol.id,
        content="Agreed!",
        parent_id=comment1.id
    )
    print(f"      └─ Carol: 'Agreed!'")
    
    # Another top-level comment
    comment4 = comment_service.add_comment(
        post_id=post.id,
        author_id=carol.id,
        content="Could you explain more about relationships?"
    )
    print(f"   Carol: 'Could you explain more about relationships?'")
    
    # Reply
    comment5 = comment_service.add_comment(
        post_id=post.id,
        author_id=alice.id,
        content="Sure! Relationships in SQLAlchemy...",
        parent_id=comment4.id
    )
    print(f"      └─ Alice: 'Sure! Relationships in SQLAlchemy...'")
    
    session.refresh(post)
    print(f"\n📊 Total comments: {post.comment_count}")


def demo_soft_delete(session: Session):
    """Demonstrate soft delete functionality"""
    print("\n" + "=" * 60)
    print("Demo: Soft Delete")
    print("=" * 60)
    
    post_service = PostService(session)
    
    alice = session.query(User).filter_by(username='alice').first()
    
    # Create a post
    print(f"\n📝 Creating draft post...")
    post = post_service.create_post(
        author_id=alice.id,
        title='Draft Post',
        slug='draft-post',
        content='This is a draft...',
        is_published=False
    )
    print(f"   ✅ Created: '{post.title}' (is_published={post.is_published})")
    
    # Publish it
    print(f"\n📢 Publishing post...")
    post_service.publish_post(post.id)
    session.refresh(post)
    print(f"   ✅ Published: is_published={post.is_published}")
    
    # Soft delete
    print(f"\n🗑️  Soft deleting post...")
    post_service.soft_delete_post(post.id)
    session.refresh(post)
    print(f"   ✅ Deleted: is_deleted={post.is_deleted}")
    print(f"   ⚠️  Post still exists in database (soft delete)")
    
    # Verify not in published posts
    published = post_service.get_published_posts()
    post_titles = [p.title for p in published]
    print(f"\n📋 Published posts: {post_titles}")
    print(f"   ✅ Draft Post not shown (is_deleted=True)")
    
    # Restore
    print(f"\n♻️  Restoring post...")
    post_service.restore_post(post.id)
    session.refresh(post)
    print(f"   ✅ Restored: is_deleted={post.is_deleted}")


def demo_personalized_feed(session: Session):
    """Demonstrate personalized feed"""
    print("\n" + "=" * 60)
    print("Demo: Personalized Feed")
    print("=" * 60)
    
    post_service = PostService(session)
    
    alice = session.query(User).filter_by(username='alice').first()
    
    print(f"\n📰 Alice's personalized feed:")
    print(f"   (Shows posts from users Alice follows)")
    
    feed = post_service.get_user_feed(alice.id)
    
    if feed:
        for post in feed:
            print(f"\n   📝 {post.title}")
            print(f"      By: {post.author.username}")
            print(f"      Likes: {post.like_count}, Views: {post.view_count}")
    else:
        print("   (No posts in feed)")


def main():
    """Run all demos"""
    print("=" * 60)
    print("BLOG PLATFORM WITH SOCIAL FEATURES - SOLUTION")
    print("=" * 60)
    
    # Create database
    engine = create_engine('sqlite:///blog_demo.db', echo=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # Setup
        setup_test_data(session)
        
        # Demos
        demo_social_features(session)
        demo_post_creation_and_likes(session)
        demo_nested_comments(session)
        demo_soft_delete(session)
        demo_personalized_feed(session)
    
    print("\n" + "=" * 60)
    print("✅ ALL DEMOS COMPLETE!")
    print("=" * 60)
    print("\n🎓 Key Concepts Demonstrated:")
    print("   ✅ Self-referential relationships (followers/following)")
    print("   ✅ Many-to-Many relationships (tags, likes)")
    print("   ✅ Nested comments (self-referential)")
    print("   ✅ Soft deletes (reversible deletion)")
    print("   ✅ Feed generation (personalized content)")
    print("   ✅ Social features (follow, like)")
    print("\n💾 Database saved to: blog_demo.db")


if __name__ == "__main__":
    main()

