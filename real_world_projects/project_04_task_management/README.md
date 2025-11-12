# Project 4: Task Management System with Teams

**Duration**: 60-90 minutes  
**Difficulty**: Medium-Advanced

## 📋 Project Overview

Build a collaborative task management system with teams, projects, tasks, assignments, and activity tracking. This project emphasizes role-based access control and complex queries.

## 🎯 Learning Objectives

- Implement role-based access control
- Design hierarchical data structures (teams → projects → tasks)
- Handle task dependencies
- Implement activity/audit logging
- Use soft deletes
- Optimize queries for dashboards

## 📐 Requirements

### Functional Requirements

1. **User & Team Management**
   - User registration and authentication
   - Create and manage teams
   - Team membership with roles (OWNER, ADMIN, MEMBER)
   - Invite users to teams

2. **Project Management**
   - Create projects within teams
   - Project visibility (PRIVATE, TEAM, PUBLIC)
   - Project status tracking
   - Archive projects (soft delete)

3. **Task Management**
   - Create, assign, and track tasks
   - Task priorities (LOW, MEDIUM, HIGH, URGENT)
   - Task status (TODO, IN_PROGRESS, REVIEW, DONE, BLOCKED)
   - Due dates and reminders
   - Task dependencies (task B depends on task A)
   - Sub-tasks
   - Task labels/tags

4. **Collaboration**
   - Task comments
   - @mention users
   - File attachments
   - Task watchers (get notified of changes)
   - Activity feed

5. **Reporting**
   - Team dashboard (tasks per status, overdue tasks)
   - User workload (assigned tasks)
   - Project progress
   - Activity timeline

### Technical Requirements

1. **Access Control**
   - Users can only see teams they're members of
   - Only ADMIN/OWNER can delete projects
   - Task visibility based on project visibility

2. **Performance**
   - Efficient dashboard queries
   - Pagination for task lists
   - Optimized activity feeds

## 🗂️ Database Schema Design

### Tables to Implement

#### 1. Users
- id (PK)
- email (unique)
- username (unique)
- password_hash
- full_name
- avatar_url
- timezone
- created_at
- last_login_at

#### 2. Teams
- id (PK)
- name
- slug (unique)
- description
- created_by (FK to Users)
- created_at
- deleted_at

#### 3. TeamMembers
- id (PK)
- team_id (FK)
- user_id (FK)
- role (OWNER, ADMIN, MEMBER)
- joined_at

#### 4. Projects
- id (PK)
- team_id (FK)
- name
- description
- visibility (PRIVATE, TEAM, PUBLIC)
- status (ACTIVE, ARCHIVED)
- owner_id (FK to Users)
- created_at
- updated_at
- deleted_at

#### 5. Tasks
- id (PK)
- project_id (FK)
- title
- description (TEXT)
- status (TODO, IN_PROGRESS, REVIEW, DONE, BLOCKED)
- priority (LOW, MEDIUM, HIGH, URGENT)
- assignee_id (FK to Users, nullable)
- reporter_id (FK to Users)
- parent_task_id (FK to Tasks, for sub-tasks)
- due_date
- estimated_hours
- actual_hours
- position (for ordering within a project)
- created_at
- updated_at
- completed_at
- deleted_at

#### 6. TaskDependencies
- id (PK)
- task_id (FK) - the dependent task
- depends_on_task_id (FK) - the task it depends on
- created_at

#### 7. TaskLabels
- id (PK)
- team_id (FK)
- name
- color
- created_at

#### 8. TaskLabelAssignments
- task_id (FK)
- label_id (FK)

#### 9. TaskComments
- id (PK)
- task_id (FK)
- author_id (FK to Users)
- content (TEXT)
- created_at
- updated_at
- deleted_at

#### 10. TaskWatchers
- task_id (FK)
- user_id (FK)
- created_at

#### 11. ActivityLog
- id (PK)
- team_id (FK)
- user_id (FK)
- action (TASK_CREATED, TASK_UPDATED, TASK_ASSIGNED, etc.)
- entity_type (TASK, PROJECT, COMMENT)
- entity_id
- details (JSON)
- created_at

## 💻 Implementation Tasks

### Task 1: Define Models (25 min)

Create all models with proper relationships and constraints.

**File**: `models.py`

### Task 2: Implement Team Service (15 min)

```python
class TeamService:
    def create_team(user_id, name, description)
    def add_member(team_id, user_id, role, invited_by)
    def remove_member(team_id, user_id)
    def update_member_role(team_id, user_id, new_role)
    def get_team_members(team_id)
    def get_user_teams(user_id)
```

**File**: `team_service.py`

### Task 3: Implement Task Service (25 min)

```python
class TaskService:
    def create_task(project_id, title, description, reporter_id, **kwargs)
    def assign_task(task_id, assignee_id)
    def update_task_status(task_id, new_status)
    def add_dependency(task_id, depends_on_task_id)
    def get_task_with_details(task_id)  # With comments, dependencies, etc.
    def get_project_tasks(project_id, filters=None)
    def get_user_tasks(user_id)
```

**File**: `task_service.py`

### Task 4: Implement Access Control (15 min)

```python
class AccessControl:
    def can_view_project(user_id, project_id)
    def can_edit_project(user_id, project_id)
    def can_delete_project(user_id, project_id)
    def can_view_task(user_id, task_id)
    def can_edit_task(user_id, task_id)
    def can_assign_task(user_id, task_id)
```

**File**: `access_control.py`

### Task 5: Implement Dashboard Queries (15 min)

```python
class DashboardService:
    def get_team_dashboard(team_id):
        """
        Return:
        - Tasks by status (counts)
        - Overdue tasks
        - Recently completed tasks
        - Active members
        """
    
    def get_user_dashboard(user_id):
        """
        Return:
        - Assigned tasks (grouped by status)
        - Tasks due today/this week
        - Recent activity
        """
    
    def get_project_progress(project_id):
        """
        Return:
        - Task completion percentage
        - Tasks by priority
        - Timeline of completions
        """
```

**File**: `dashboard_service.py`

## 🧪 Test Scenarios

### Scenario 1: Team Collaboration
```python
# Create team
# Add members with different roles
# Create project
# Verify members can see project
# Create tasks
# Assign tasks to members
```

### Scenario 2: Task Dependencies
```python
# Create Task A
# Create Task B that depends on Task A
# Try to complete Task B before Task A (should warn/prevent)
# Complete Task A
# Now Task B can be completed
```

### Scenario 3: Access Control
```python
# User creates private project
# Other team members should not see it
# Change visibility to TEAM
# Now team members can see it
# Only ADMIN can delete
```

### Scenario 4: Dashboard Performance
```python
# Create 100 tasks across multiple projects
# Query team dashboard
# Should be fast (proper joins, no N+1)
# Should return aggregated data
```

## 🚀 Starter Code

**File**: `main.py`

```python
"""
Task Management System with Teams
Focus on access control and efficient queries.
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import declarative_base, relationship, Session
from datetime import datetime, timedelta
import enum

Base = declarative_base()

class TeamRole(enum.Enum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    MEMBER = "MEMBER"

class TaskStatus(enum.Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    REVIEW = "REVIEW"
    DONE = "DONE"
    BLOCKED = "BLOCKED"

class TaskPriority(enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"

class ProjectVisibility(enum.Enum):
    PRIVATE = "PRIVATE"
    TEAM = "TEAM"
    PUBLIC = "PUBLIC"

# TODO: Define your models

class TaskService:
    def __init__(self, session):
        self.session = session
    
    def create_task(self, project_id, title, reporter_id, **kwargs):
        """Create a new task"""
        # TODO: Implement
        # - Verify reporter has access to project
        # - Create task
        # - Log activity
        pass
    
    def add_dependency(self, task_id, depends_on_task_id):
        """Add task dependency - prevent circular dependencies!"""
        # TODO: Implement with cycle detection
        pass

class AccessControl:
    def __init__(self, session):
        self.session = session
    
    def can_view_project(self, user_id, project_id):
        """Check if user can view project"""
        # TODO: Implement
        # - If PUBLIC, anyone can view
        # - If TEAM, user must be team member
        # - If PRIVATE, user must be project owner
        pass

class DashboardService:
    def __init__(self, session):
        self.session = session
    
    def get_team_dashboard(self, team_id, user_id):
        """Get team dashboard data - must be efficient!"""
        # TODO: Implement with optimized queries
        pass

def main():
    engine = create_engine('sqlite:///taskmanager.db', echo=True)
    Base.metadata.create_all(engine)
    
    # TODO: Test your implementation

if __name__ == "__main__":
    main()
```

## ✅ Completion Checklist

- [ ] All models defined
- [ ] Team management working
- [ ] Role-based access control working
- [ ] Task CRUD operations working
- [ ] Task dependencies working (with cycle detection)
- [ ] Sub-tasks working
- [ ] Comments working
- [ ] Activity logging working
- [ ] Dashboard queries optimized
- [ ] Access control tests passing

## 🎓 Reflection Questions

1. How did you implement role-based access control?
2. How did you prevent circular task dependencies?
3. How did you optimize the dashboard queries?
4. What indexes would you add for better performance?
5. How did you handle soft deletes in queries?

## 🌟 Extension Ideas

- Add Kanban board view
- Implement sprints/milestones
- Add time tracking
- Email notifications
- Real-time updates (WebSockets)
- Recurring tasks
- Task templates
- Gantt chart data
- Calendar view

---

**Good luck! 🚀**

