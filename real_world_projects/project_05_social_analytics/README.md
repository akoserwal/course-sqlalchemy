# Project 5: Social Media Analytics Platform

**Duration**: 3-4 hours  
**Difficulty**: Advanced

## 🎯 Project Overview

Build a high-performance social media analytics platform that handles millions of user interactions. This project focuses on:

- **Data Model Design**: Complex relationships and efficient schema design
- **Indexing Strategies**: Optimal indexes for mixed workloads
- **Read vs Write Optimization**: Handle both heavy writes and analytics queries
- **Consistency Patterns**: Manage denormalized counters and aggregates
- **Performance**: Sub-second queries on large datasets

---

## 📋 Business Requirements

### Core Features

1. **User Management**
   - User profiles
   - Follow/unfollow relationships
   - User statistics (followers, following, posts)

2. **Content System**
   - Posts (text, images, hashtags)
   - Comments on posts
   - Likes on posts and comments
   - Hashtag tracking

3. **Analytics** (Read-Heavy)
   - Trending posts (last 24 hours)
   - Top hashtags
   - User engagement metrics
   - Content performance over time
   - Follower growth tracking

4. **Feed Generation** (Read-Heavy)
   - User's personal feed (posts from followed users)
   - Trending feed (popular content)
   - Hashtag feeds

### Performance Requirements

- **Writes**:
  - 10,000 posts/minute
  - 50,000 likes/minute
  - 5,000 follows/minute

- **Reads**:
  - Feed generation: < 100ms
  - Analytics queries: < 500ms
  - Trending content: < 200ms

- **Scale**:
  - 10 million users
  - 100 million posts
  - 1 billion likes
  - 500 million follows

---

## 🏗️ Design Challenges

### Challenge 1: Data Model Design

**Question**: How do you model:
- Many-to-many follows (users follow users)?
- Posts with hashtags?
- Likes on posts vs likes on comments?
- Time-series analytics data?

**Considerations**:
- Normalization vs denormalization
- Self-referential relationships
- Polymorphic relationships
- Historical data tracking

### Challenge 2: Indexing Strategy

**Read-Heavy Queries**:
- Get user's feed (posts from followed users)
- Find trending posts (by likes, timeframe)
- Get posts by hashtag
- Get user's posts sorted by date

**Write-Heavy Operations**:
- Create post (with hashtags)
- Like/unlike content
- Follow/unfollow users

**Question**: What indexes do you need? What's the trade-off?

### Challenge 3: Counters & Aggregates

**Problem**: Counting is expensive!

```sql
-- SLOW on 1 billion likes!
SELECT COUNT(*) FROM likes WHERE post_id = 123;
```

**Solution Options**:
1. **Denormalize**: Store `like_count` on post (eventual consistency)
2. **Cache**: Redis counters
3. **Approximate**: Probabilistic counters

**Question**: How do you maintain consistency?

### Challenge 4: Read vs Write Optimization

**Scenario 1: New Post** (Write-Heavy)
- Insert post
- Parse hashtags
- Insert hashtag associations
- Update user post count
- Minimal indexes needed!

**Scenario 2: Feed Generation** (Read-Heavy)
- Find followed users (need index!)
- Get their recent posts (need composite index!)
- Sort by date (index helps!)
- Paginate results

**Question**: How do you optimize both?

---

## 📊 Schema Design Tasks

### Task 1: Design Core Tables

Design tables for:
- Users (with statistics)
- Posts (with denormalized counts)
- Comments
- Likes (posts and comments)
- Follows
- Hashtags
- Post-Hashtag associations

**Decisions to make**:
- What to normalize?
- What to denormalize?
- Where to use counters?

### Task 2: Indexing Strategy

For each table, decide:
- What indexes are needed?
- Single-column or composite?
- What's the column order?
- Any partial or covering indexes?

**Example decisions**:
```python
# Posts table
# Queries:
#   1. Get user's posts: WHERE user_id = X ORDER BY created_at DESC
#   2. Trending posts: WHERE created_at > DATE ORDER BY like_count DESC
#   3. Hashtag posts: JOIN hashtags WHERE hashtag = X ORDER BY date

# What indexes?
# Option A: (user_id, created_at)
# Option B: (created_at, like_count)
# Option C: Both?
```

### Task 3: Consistency Strategy

**Denormalized Fields**:
- `user.follower_count`
- `user.following_count`
- `user.post_count`
- `post.like_count`
- `post.comment_count`
- `hashtag.post_count`

**Question**: When/how do you update these?

Options:
1. **Immediate**: Update in same transaction (slower writes)
2. **Async**: Update via background job (eventual consistency)
3. **Scheduled**: Recalculate nightly (stale data)
4. **Hybrid**: Immediate for critical, async for less critical

### Task 4: Time-Series Analytics

**Requirements**:
- Track daily active users
- Track post creation over time
- Track engagement metrics

**Schema options**:
1. **Aggregate table**: Pre-calculated daily stats
2. **Raw events**: Query on-demand
3. **Hybrid**: Raw + aggregates

---

## 🎯 Implementation Tasks

### Part 1: Core Data Model (1 hour)

1. Design and implement all tables
2. Add appropriate relationships
3. Add constraints (foreign keys, checks)
4. Document design decisions

### Part 2: Indexing (45 minutes)

1. Add indexes for feed queries
2. Add indexes for analytics
3. Add composite indexes
4. Test query performance

### Part 3: Counter Management (45 minutes)

1. Implement denormalized counters
2. Create update mechanism (triggers or application)
3. Handle race conditions
4. Test consistency

### Part 4: Performance Testing (45 minutes)

1. Create test data (millions of rows)
2. Test feed generation performance
3. Test analytics queries
4. Identify and fix bottlenecks

---

## 📈 Success Criteria

### Functional Requirements

- ✅ Users can follow/unfollow
- ✅ Users can create posts with hashtags
- ✅ Users can like posts/comments
- ✅ Feed generation works correctly
- ✅ Analytics queries return accurate data

### Performance Requirements

- ✅ Feed generation: < 100ms for 1000 followed users
- ✅ Trending posts: < 200ms for last 24 hours
- ✅ Post creation: < 50ms
- ✅ Like operation: < 10ms
- ✅ Analytics: < 500ms on full dataset

### Design Requirements

- ✅ Properly normalized where appropriate
- ✅ Strategically denormalized for performance
- ✅ Optimal indexes (not too many, not too few)
- ✅ Consistency maintained for counters
- ✅ Scalable to millions of records

---

## 💡 Learning Objectives

After completing this project, you will understand:

### Data Modeling
- When to normalize vs denormalize
- How to model many-to-many relationships
- Self-referential relationships (follows)
- Polymorphic relationships (likes)
- Time-series data modeling

### Indexing
- Index selection for mixed workloads
- Composite index design
- Covering indexes for common queries
- Partial indexes for subsets
- Index maintenance strategies

### Performance
- Read vs write trade-offs
- Batch operations
- Query optimization
- Counter maintenance
- Caching strategies

### Consistency
- Strong vs eventual consistency
- Denormalized counter management
- Race condition handling
- Transaction isolation
- Consistency verification

---

## 🚀 Getting Started

### Step 1: Analyze Requirements

Read through the business requirements and understand:
- What queries will be most common?
- What's the read/write ratio?
- What consistency guarantees are needed?

### Step 2: Design Schema

Create your schema design:
- Sketch out tables and relationships
- Identify what to denormalize
- Plan indexing strategy

### Step 3: Implement

Build the solution:
- Create models with SQLAlchemy
- Add indexes
- Implement counter management
- Test performance

### Step 4: Optimize

Profile and optimize:
- Use EXPLAIN to analyze queries
- Add missing indexes
- Remove unused indexes
- Optimize hot paths

---

## 📚 Helpful Resources

### Related Sessions
- Session 10: Database Design & Optimization
- Session 11: Mastering Database Indexes
- Session 7: Transactions and ACID

### Key Concepts
- Composite indexes and column order
- Covering indexes
- Denormalization strategies
- Counter management patterns
- Query optimization

---

## 🎓 Bonus Challenges

1. **Sharding Strategy**: How would you shard by user?
2. **Caching Layer**: Add Redis for hot data
3. **Real-time Updates**: WebSocket for live feed updates
4. **Search**: Add full-text search on posts
5. **Recommendations**: ML-based content recommendations

---

## 📝 Deliverables

1. Complete data model with relationships
2. Indexing strategy document
3. Working implementation
4. Performance test results
5. Design decisions documentation

**Ready?** Check out the [Solution](solution/) for a complete implementation!

---

## 💭 Design Questions to Consider

Before you start, think about:

1. **Follows Table**: Should it have just (follower_id, following_id) or more?
2. **Posts**: Store hashtags as text or separate table?
3. **Likes**: One table or separate for posts vs comments?
4. **Counters**: Update immediately or asynchronously?
5. **Feed**: Generate on-the-fly or pre-compute?
6. **Analytics**: Real-time or batch processed?
7. **Indexes**: How many is too many?

Good luck! 🚀

