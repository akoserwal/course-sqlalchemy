"""
Task Management System with Teams - Solution
Business Logic Services

This demonstrates:
- Permission checking
- Task dependencies (DAG validation)
- Complex queries
- Team management
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, func
from models import (
    User, Team, TeamMember, Project, Task, TaskDependency,
    Tag, TaskTag, Comment,
    UserRole, TeamMemberRole, TaskStatus, TaskPriority
)
from datetime import datetime
from typing import List, Optional


class TeamService:
    """Team management"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_team(self, name: str, creator_id: int, description: str = None) -> Team:
        """Create a new team with creator as owner"""
        team = Team(name=name, description=description)
        self.session.add(team)
        self.session.flush()
        
        # Add creator as owner
        team_member = TeamMember(
            team_id=team.id,
            user_id=creator_id,
            role=TeamMemberRole.OWNER
        )
        self.session.add(team_member)
        self.session.commit()
        
        return team
    
    def add_member(
        self,
        team_id: int,
        user_id: int,
        role: TeamMemberRole = TeamMemberRole.MEMBER,
        added_by_id: int = None
    ) -> TeamMember:
        """
        Add member to team
        
        Permission check: Only OWNER or ADMIN can add members
        """
        # Check permission
        if added_by_id:
            if not self.check_permission(team_id, added_by_id, [TeamMemberRole.OWNER, TeamMemberRole.ADMIN]):
                raise PermissionError("Only team owner/admin can add members")
        
        # Check if already member
        existing = self.session.query(TeamMember).filter_by(
            team_id=team_id,
            user_id=user_id
        ).first()
        
        if existing:
            raise ValueError("User is already a team member")
        
        member = TeamMember(
            team_id=team_id,
            user_id=user_id,
            role=role
        )
        
        self.session.add(member)
        self.session.commit()
        
        return member
    
    def remove_member(self, team_id: int, user_id: int, removed_by_id: int):
        """
        Remove member from team
        
        Permission check: Only OWNER or ADMIN can remove members
        Cannot remove the last owner
        """
        # Check permission
        if not self.check_permission(team_id, removed_by_id, [TeamMemberRole.OWNER, TeamMemberRole.ADMIN]):
            raise PermissionError("Only team owner/admin can remove members")
        
        member = self.session.query(TeamMember).filter_by(
            team_id=team_id,
            user_id=user_id
        ).first()
        
        if not member:
            raise ValueError("User is not a team member")
        
        # Check if removing last owner
        if member.role == TeamMemberRole.OWNER:
            owner_count = self.session.query(TeamMember).filter_by(
                team_id=team_id,
                role=TeamMemberRole.OWNER
            ).count()
            
            if owner_count <= 1:
                raise ValueError("Cannot remove the last owner")
        
        self.session.delete(member)
        self.session.commit()
    
    def check_permission(
        self,
        team_id: int,
        user_id: int,
        required_roles: List[TeamMemberRole]
    ) -> bool:
        """Check if user has required role in team"""
        member = self.session.query(TeamMember).filter_by(
            team_id=team_id,
            user_id=user_id
        ).first()
        
        if not member:
            return False
        
        return member.role in required_roles
    
    def get_team_members(self, team_id: int) -> List[TeamMember]:
        """Get all team members"""
        return self.session.query(TeamMember).filter_by(team_id=team_id).all()


class ProjectService:
    """Project management"""
    
    def __init__(self, session: Session):
        self.session = session
        self.team_service = TeamService(session)
    
    def create_project(
        self,
        team_id: int,
        creator_id: int,
        name: str,
        description: str = None
    ) -> Project:
        """
        Create a new project
        
        Permission check: Must be team member
        """
        # Check team membership
        member = self.session.query(TeamMember).filter_by(
            team_id=team_id,
            user_id=creator_id
        ).first()
        
        if not member:
            raise PermissionError("Only team members can create projects")
        
        project = Project(
            team_id=team_id,
            creator_id=creator_id,
            name=name,
            description=description
        )
        
        self.session.add(project)
        self.session.commit()
        
        return project
    
    def get_team_projects(self, team_id: int) -> List[Project]:
        """Get all projects for a team"""
        return self.session.query(Project).filter_by(
            team_id=team_id,
            is_active=True
        ).all()


class TaskService:
    """Task management with dependencies"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_task(
        self,
        project_id: int,
        creator_id: int,
        title: str,
        description: str = None,
        assignee_id: int = None,
        priority: TaskPriority = TaskPriority.MEDIUM,
        due_date: datetime = None
    ) -> Task:
        """Create a new task"""
        task = Task(
            project_id=project_id,
            creator_id=creator_id,
            assignee_id=assignee_id,
            title=title,
            description=description,
            priority=priority,
            due_date=due_date
        )
        
        self.session.add(task)
        self.session.commit()
        
        return task
    
    def add_dependency(self, task_id: int, depends_on_id: int):
        """
        Add task dependency
        
        Validates:
        - No circular dependencies
        - Tasks are in same project
        - Dependency doesn't already exist
        """
        task = self.session.get(Task, task_id)
        depends_on = self.session.get(Task, depends_on_id)
        
        if not task or not depends_on:
            raise ValueError("Task not found")
        
        if task.project_id != depends_on.project_id:
            raise ValueError("Tasks must be in same project")
        
        # Check for circular dependency
        if self._would_create_cycle(task_id, depends_on_id):
            raise ValueError("This would create a circular dependency")
        
        # Check if dependency already exists
        existing = self.session.query(TaskDependency).filter_by(
            task_id=task_id,
            depends_on_id=depends_on_id
        ).first()
        
        if existing:
            raise ValueError("Dependency already exists")
        
        dependency = TaskDependency(
            task_id=task_id,
            depends_on_id=depends_on_id
        )
        
        self.session.add(dependency)
        self.session.commit()
    
    def _would_create_cycle(self, task_id: int, depends_on_id: int) -> bool:
        """
        Check if adding dependency would create a cycle
        
        Uses DFS to detect cycles in the dependency graph
        """
        visited = set()
        
        def dfs(current_id: int) -> bool:
            if current_id == task_id:
                return True  # Found cycle
            
            if current_id in visited:
                return False
            
            visited.add(current_id)
            
            # Get all tasks that current_id depends on
            dependencies = self.session.query(TaskDependency).filter_by(
                task_id=current_id
            ).all()
            
            for dep in dependencies:
                if dfs(dep.depends_on_id):
                    return True
            
            return False
        
        return dfs(depends_on_id)
    
    def update_status(self, task_id: int, new_status: TaskStatus):
        """
        Update task status
        
        Validates dependencies if marking as done
        """
        task = self.session.get(Task, task_id)
        if not task:
            raise ValueError("Task not found")
        
        # If marking as IN_PROGRESS, check dependencies
        if new_status == TaskStatus.IN_PROGRESS:
            blocked_by = self.get_blocking_tasks(task_id)
            if blocked_by:
                blocking_titles = [t.title for t in blocked_by]
                raise ValueError(
                    f"Cannot start task. Blocked by: {', '.join(blocking_titles)}"
                )
        
        task.status = new_status
        
        if new_status == TaskStatus.DONE:
            task.completed_at = datetime.utcnow()
        
        self.session.commit()
    
    def get_blocking_tasks(self, task_id: int) -> List[Task]:
        """Get tasks that are blocking this task (incomplete dependencies)"""
        dependencies = self.session.query(TaskDependency).filter_by(
            task_id=task_id
        ).all()
        
        blocking = []
        for dep in dependencies:
            task = self.session.get(Task, dep.depends_on_id)
            if task.status != TaskStatus.DONE:
                blocking.append(task)
        
        return blocking
    
    def get_dependent_tasks(self, task_id: int) -> List[Task]:
        """Get tasks that depend on this task"""
        dependents = self.session.query(TaskDependency).filter_by(
            depends_on_id=task_id
        ).all()
        
        tasks = []
        for dep in dependents:
            task = self.session.get(Task, dep.task_id)
            tasks.append(task)
        
        return tasks
    
    def assign_task(self, task_id: int, assignee_id: int):
        """Assign task to user"""
        task = self.session.get(Task, task_id)
        if not task:
            raise ValueError("Task not found")
        
        # Verify assignee is team member
        project = task.project
        member = self.session.query(TeamMember).filter_by(
            team_id=project.team_id,
            user_id=assignee_id
        ).first()
        
        if not member:
            raise ValueError("Assignee must be a team member")
        
        task.assignee_id = assignee_id
        self.session.commit()
    
    def add_tag(self, task_id: int, tag_name: str):
        """Add tag to task"""
        task = self.session.get(Task, task_id)
        if not task:
            raise ValueError("Task not found")
        
        # Get or create tag
        tag = self.session.query(Tag).filter_by(name=tag_name).first()
        if not tag:
            tag = Tag(name=tag_name)
            self.session.add(tag)
            self.session.flush()
        
        # Check if already tagged
        existing = self.session.query(TaskTag).filter_by(
            task_id=task_id,
            tag_id=tag.id
        ).first()
        
        if existing:
            return
        
        task_tag = TaskTag(task_id=task_id, tag_id=tag.id)
        self.session.add(task_tag)
        self.session.commit()
    
    def get_user_tasks(
        self,
        user_id: int,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None
    ) -> List[Task]:
        """Get tasks assigned to user with optional filters"""
        query = self.session.query(Task).filter_by(assignee_id=user_id)
        
        if status:
            query = query.filter(Task.status == status)
        
        if priority:
            query = query.filter(Task.priority == priority)
        
        return query.order_by(desc(Task.priority), Task.due_date).all()
    
    def get_overdue_tasks(self, project_id: int = None) -> List[Task]:
        """Get overdue tasks"""
        query = self.session.query(Task).filter(
            Task.due_date < datetime.utcnow(),
            Task.status.notin_([TaskStatus.DONE, TaskStatus.CANCELLED])
        )
        
        if project_id:
            query = query.filter(Task.project_id == project_id)
        
        return query.order_by(Task.due_date).all()
    
    def add_comment(self, task_id: int, author_id: int, content: str) -> Comment:
        """Add comment to task"""
        comment = Comment(
            task_id=task_id,
            author_id=author_id,
            content=content
        )
        
        self.session.add(comment)
        self.session.commit()
        
        return comment

