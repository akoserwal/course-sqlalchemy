"""
Task Management System with Teams - Solution
Models Definition

This demonstrates:
- Complex Many-to-Many with association objects
- Role-based permissions
- Task dependencies (DAG)
- Rich querying capabilities
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Text, Boolean,
    DateTime, ForeignKey, Enum, CheckConstraint, Index, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()


class UserRole(enum.Enum):
    """User role in organization"""
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    MEMBER = "MEMBER"


class TeamMemberRole(enum.Enum):
    """Team member role"""
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    MEMBER = "MEMBER"


class TaskStatus(enum.Enum):
    """Task status"""
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    IN_REVIEW = "IN_REVIEW"
    DONE = "DONE"
    CANCELLED = "CANCELLED"


class TaskPriority(enum.Enum):
    """Task priority"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class User(Base):
    """User model"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(Enum(UserRole), default=UserRole.MEMBER, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    team_memberships = relationship('TeamMember', back_populates='user', cascade='all, delete-orphan')
    created_projects = relationship('Project', back_populates='creator')
    assigned_tasks = relationship('Task', back_populates='assignee')
    created_tasks = relationship('Task', foreign_keys='Task.creator_id')
    comments = relationship('Comment', back_populates='author')
    
    def __repr__(self):
        return f"<User(username='{self.username}', role={self.role.value})>"


class Team(Base):
    """Team model"""
    __tablename__ = 'teams'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    members = relationship('TeamMember', back_populates='team', cascade='all, delete-orphan')
    projects = relationship('Project', back_populates='team')
    
    def __repr__(self):
        return f"<Team(name='{self.name}')>"


class TeamMember(Base):
    """
    Association object for Team-User Many-to-Many
    Includes additional data (role, joined date)
    """
    __tablename__ = 'team_members'
    
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    role = Column(Enum(TeamMemberRole), default=TeamMemberRole.MEMBER, nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    team = relationship('Team', back_populates='members')
    user = relationship('User', back_populates='team_memberships')
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('team_id', 'user_id', name='unique_team_member'),
        Index('idx_team_member_team', 'team_id'),
        Index('idx_team_member_user', 'user_id'),
    )
    
    def __repr__(self):
        return f"<TeamMember(team_id={self.team_id}, user_id={self.user_id}, role={self.role.value})>"


class Project(Base):
    """Project model"""
    __tablename__ = 'projects'
    
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False)
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship('Team', back_populates='projects')
    creator = relationship('User', back_populates='created_projects')
    tasks = relationship('Task', back_populates='project', cascade='all, delete-orphan')
    
    # Indexes
    __table_args__ = (
        Index('idx_project_team', 'team_id'),
        Index('idx_project_creator', 'creator_id'),
    )
    
    def __repr__(self):
        return f"<Project(name='{self.name}', team_id={self.team_id})>"


class Task(Base):
    """Task model with dependencies"""
    __tablename__ = 'tasks'
    
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False)
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    assignee_id = Column(Integer, ForeignKey('users.id'))
    title = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    priority = Column(Enum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)
    estimated_hours = Column(Integer)
    actual_hours = Column(Integer)
    due_date = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship('Project', back_populates='tasks')
    assignee = relationship('User', foreign_keys=[assignee_id], back_populates='assigned_tasks')
    creator = relationship('User', foreign_keys=[creator_id])
    comments = relationship('Comment', back_populates='task', cascade='all, delete-orphan')
    tags = relationship('TaskTag', back_populates='task', cascade='all, delete-orphan')
    
    # Task dependencies
    dependencies = relationship(
        'TaskDependency',
        foreign_keys='TaskDependency.task_id',
        back_populates='task'
    )
    dependents = relationship(
        'TaskDependency',
        foreign_keys='TaskDependency.depends_on_id',
        back_populates='depends_on_task'
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_task_project', 'project_id'),
        Index('idx_task_assignee', 'assignee_id'),
        Index('idx_task_status', 'status'),
        Index('idx_task_priority', 'priority'),
        Index('idx_task_due_date', 'due_date'),
    )
    
    @property
    def is_overdue(self):
        """Check if task is overdue"""
        if self.due_date and self.status not in [TaskStatus.DONE, TaskStatus.CANCELLED]:
            return datetime.utcnow() > self.due_date
        return False
    
    def __repr__(self):
        return f"<Task(title='{self.title}', status={self.status.value}, priority={self.priority.value})>"


class TaskDependency(Base):
    """
    Task dependencies - represents a DAG (Directed Acyclic Graph)
    Task A depends on Task B means: Task A cannot start until Task B is done
    """
    __tablename__ = 'task_dependencies'
    
    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey('tasks.id'), nullable=False)  # The dependent task
    depends_on_id = Column(Integer, ForeignKey('tasks.id'), nullable=False)  # The task it depends on
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    task = relationship('Task', foreign_keys=[task_id], back_populates='dependencies')
    depends_on_task = relationship('Task', foreign_keys=[depends_on_id], back_populates='dependents')
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('task_id', 'depends_on_id', name='unique_dependency'),
        CheckConstraint('task_id != depends_on_id', name='no_self_dependency'),
        Index('idx_dependency_task', 'task_id'),
        Index('idx_dependency_depends_on', 'depends_on_id'),
    )
    
    def __repr__(self):
        return f"<TaskDependency(task_id={self.task_id}, depends_on={self.depends_on_id})>"


class Tag(Base):
    """Tag model for categorizing tasks"""
    __tablename__ = 'tags'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    color = Column(String(7))  # Hex color code
    
    # Relationships
    task_tags = relationship('TaskTag', back_populates='tag')
    
    def __repr__(self):
        return f"<Tag(name='{self.name}')>"


class TaskTag(Base):
    """Association table for Task-Tag Many-to-Many"""
    __tablename__ = 'task_tags'
    
    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey('tasks.id'), nullable=False)
    tag_id = Column(Integer, ForeignKey('tags.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    task = relationship('Task', back_populates='tags')
    tag = relationship('Tag', back_populates='task_tags')
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('task_id', 'tag_id', name='unique_task_tag'),
    )


class Comment(Base):
    """Comment on tasks"""
    __tablename__ = 'comments'
    
    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey('tasks.id'), nullable=False)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    task = relationship('Task', back_populates='comments')
    author = relationship('User', back_populates='comments')
    
    # Indexes
    __table_args__ = (
        Index('idx_comment_task', 'task_id'),
        Index('idx_comment_author', 'author_id'),
    )
    
    def __repr__(self):
        return f"<Comment(task_id={self.task_id}, author_id={self.author_id})>"


# Database setup
def create_database(database_url='sqlite:///task_management.db'):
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

