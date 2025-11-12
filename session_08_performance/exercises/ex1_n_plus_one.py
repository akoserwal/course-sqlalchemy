"""
Exercise 1: Finding and Fixing N+1 Problems
Duration: 20 minutes
Difficulty: Medium

OBJECTIVE:
Learn to identify N+1 query problems and fix them with eager loading.

SCENARIO:
You have a blog with authors, posts, and comments. The current code has
performance issues due to lazy loading.
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, event
from sqlalchemy.orm import declarative_base, Session, relationship, joinedload, selectinload
import time

Base = declarative_base()

class Author(Base):
    __tablename__ = 'authors'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    
    posts = relationship('Post', back_populates='author')

class Post(Base):
    __tablename__ = 'posts'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    author_id = Column(Integer, ForeignKey('authors.id'))
    
    author = relationship('Author', back_populates='posts')
    comments = relationship('Comment', back_populates='post')

class Comment(Base):
    __tablename__ = 'comments'
    
    id = Column(Integer, primary_key=True)
    content = Column(Text)
    post_id = Column(Integer, ForeignKey('posts.id'))
    
    post = relationship('Post', back_populates='comments')

# Setup
engine = create_engine('sqlite:///blog.db', echo=False)
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

# Track queries
query_count = 0

@event.listens_for(engine, "after_cursor_execute")
def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    global query_count
    query_count += 1

def create_sample_data():
    """Create 10 authors, each with 5 posts, each with 3 comments"""
    with Session(engine) as session:
        for i in range(10):
            author = Author(name=f'Author {i}')
            for j in range(5):
                post = Post(title=f'Post {j} by Author {i}', author=author)
                for k in range(3):
                    comment = Comment(content=f'Comment {k}', post=post)
                    session.add(comment)
        session.commit()

def task1_demonstrate_n_plus_one():
    """PROBLEM: This code has N+1 queries"""
    global query_count
    query_count = 0
    
    print("\n" + "=" * 60)
    print("Task 1: N+1 Problem (Lazy Loading)")
    print("=" * 60)
    
    start = time.time()
    
    with Session(engine) as session:
        # Query all authors (1 query)
        authors = session.query(Author).all()
        
        # For each author, get their posts (N queries!)
        for author in authors:
            print(f"\n{author.name}:")
            for post in author.posts:  # Lazy load!
                print(f"  - {post.title}")
                # And their comments (N*M more queries!)
                print(f"    Comments: {len(post.comments)}")
    
    elapsed = time.time() - start
    print(f"\n⚠️  Queries executed: {query_count}")
    print(f"⏱️  Time: {elapsed:.4f}s")
    print(f"💡 Expected: 1 + 10 + (10 * 5) = 61 queries")

def task2_fix_with_joinedload():
    """FIX: Use joinedload for eager loading"""
    global query_count
    query_count = 0
    
    print("\n" + "=" * 60)
    print("Task 2: Fixed with joinedload")
    print("=" * 60)
    
    start = time.time()
    
    with Session(engine) as session:
        # TODO: Add joinedload to eager load posts and comments
        # Hint: .options(joinedload(Author.posts).joinedload(Post.comments))
        authors = session.query(Author)\
            .options(
                joinedload(Author.posts)
                .joinedload(Post.comments)
            )\
            .all()
        
        for author in authors:
            print(f"\n{author.name}:")
            for post in author.posts:
                print(f"  - {post.title}")
                print(f"    Comments: {len(post.comments)}")
    
    elapsed = time.time() - start
    print(f"\n✅ Queries executed: {query_count}")
    print(f"⏱️  Time: {elapsed:.4f}s")
    print(f"💡 Should be just 1 query with JOINs")

def task3_fix_with_selectinload():
    """FIX: Use selectinload (better for large collections)"""
    global query_count
    query_count = 0
    
    print("\n" + "=" * 60)
    print("Task 3: Fixed with selectinload")
    print("=" * 60)
    
    start = time.time()
    
    with Session(engine) as session:
        # TODO: Use selectinload instead
        # Hint: .options(selectinload(Author.posts).selectinload(Post.comments))
        authors = session.query(Author)\
            .options(
                selectinload(Author.posts)
                .selectinload(Post.comments)
            )\
            .all()
        
        for author in authors:
            print(f"\n{author.name}:")
            for post in author.posts:
                print(f"  - {post.title}")
                print(f"    Comments: {len(post.comments)}")
    
    elapsed = time.time() - start
    print(f"\n✅ Queries executed: {query_count}")
    print(f"⏱️  Time: {elapsed:.4f}s")
    print(f"💡 Should be 3 queries (authors, posts, comments)")

def main():
    print("=" * 60)
    print("Exercise 1: N+1 Query Problem")
    print("=" * 60)
    
    create_sample_data()
    
    task1_demonstrate_n_plus_one()
    task2_fix_with_joinedload()
    task3_fix_with_selectinload()
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("  - Lazy loading causes N+1 queries")
    print("  - joinedload() uses JOINs (1 query)")
    print("  - selectinload() uses IN (fewer queries)")
    print("  - Always profile your queries!")
    print("=" * 60)

if __name__ == "__main__":
    main()

