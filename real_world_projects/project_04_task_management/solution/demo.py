"""
Task Management System with Teams - Solution Demo

Demonstrates:
- Team and permission management
- Task dependencies (DAG)
- Complex queries
- Role-based access control
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models import (
    Base, User, Team, Project, Task,
    UserRole, TeamMemberRole, TaskStatus, TaskPriority
)
from services import TeamService, ProjectService, TaskService
from datetime import datetime, timedelta


def setup_test_data(session: Session):
    """Create test data"""
    print("\n📦 Setting up test data...")
    
    # Create users
    users = [
        User(username='alice', email='alice@company.com', password_hash='hash1',
             full_name='Alice Johnson', role=UserRole.MANAGER),
        User(username='bob', email='bob@company.com', password_hash='hash2',
             full_name='Bob Smith', role=UserRole.MEMBER),
        User(username='carol', email='carol@company.com', password_hash='hash3',
             full_name='Carol Davis', role=UserRole.MEMBER),
        User(username='dave', email='dave@company.com', password_hash='hash4',
             full_name='Dave Wilson', role=UserRole.MEMBER),
    ]
    
    session.add_all(users)
    session.commit()
    
    print("✅ Test data created:")
    print(f"   - {len(users)} users")


def demo_team_management(session: Session):
    """Demonstrate team creation and member management"""
    print("\n" + "=" * 60)
    print("Demo: Team Management")
    print("=" * 60)
    
    team_service = TeamService(session)
    
    alice = session.query(User).filter_by(username='alice').first()
    bob = session.query(User).filter_by(username='bob').first()
    carol = session.query(User).filter_by(username='carol').first()
    
    # Create team
    print(f"\n👥 Creating team...")
    team = team_service.create_team(
        name='Engineering Team',
        creator_id=alice.id,
        description='Main engineering team'
    )
    print(f"   ✅ Team created: {team.name}")
    print(f"   ✅ Alice is the OWNER")
    
    # Add members
    print(f"\n➕ Adding team members...")
    
    team_service.add_member(
        team_id=team.id,
        user_id=bob.id,
        role=TeamMemberRole.ADMIN,
        added_by_id=alice.id
    )
    print(f"   ✅ Added Bob as ADMIN")
    
    team_service.add_member(
        team_id=team.id,
        user_id=carol.id,
        role=TeamMemberRole.MEMBER,
        added_by_id=alice.id
    )
    print(f"   ✅ Added Carol as MEMBER")
    
    # Show team
    members = team_service.get_team_members(team.id)
    print(f"\n📊 Team roster:")
    for member in members:
        print(f"   - {member.user.full_name}: {member.role.value}")


def demo_permission_check(session: Session):
    """Demonstrate permission checking"""
    print("\n" + "=" * 60)
    print("Demo: Permission Checking")
    print("=" * 60)
    
    team_service = TeamService(session)
    
    team = session.query(Team).first()
    alice = session.query(User).filter_by(username='alice').first()
    carol = session.query(User).filter_by(username='carol').first()
    dave = session.query(User).filter_by(username='dave').first()
    
    print(f"\n🔒 Permission checks:")
    
    # Carol tries to add a member (should fail)
    print(f"\n⚠️  Carol (MEMBER) tries to add Dave to team...")
    
    try:
        team_service.add_member(
            team_id=team.id,
            user_id=dave.id,
            added_by_id=carol.id
        )
        print("❌ ERROR: Should have failed!")
    except PermissionError as e:
        print(f"✅ Correctly rejected: {e}")
    
    # Alice adds Dave (should succeed)
    print(f"\n✅ Alice (OWNER) adds Dave to team...")
    team_service.add_member(
        team_id=team.id,
        user_id=dave.id,
        added_by_id=alice.id
    )
    print(f"   ✅ Success! Dave is now a member")


def demo_project_and_tasks(session: Session):
    """Demonstrate project and task creation"""
    print("\n" + "=" * 60)
    print("Demo: Projects & Tasks")
    print("=" * 60)
    
    project_service = ProjectService(session)
    task_service = TaskService(session)
    
    team = session.query(Team).first()
    alice = session.query(User).filter_by(username='alice').first()
    bob = session.query(User).filter_by(username='bob').first()
    carol = session.query(User).filter_by(username='carol').first()
    
    # Create project
    print(f"\n📁 Creating project...")
    project = project_service.create_project(
        team_id=team.id,
        creator_id=alice.id,
        name='Website Redesign',
        description='Redesign company website'
    )
    print(f"   ✅ Project created: {project.name}")
    
    # Create tasks
    print(f"\n✅ Creating tasks...")
    
    task1 = task_service.create_task(
        project_id=project.id,
        creator_id=alice.id,
        title='Design mockups',
        description='Create design mockups for new website',
        assignee_id=carol.id,
        priority=TaskPriority.HIGH,
        due_date=datetime.utcnow() + timedelta(days=7)
    )
    print(f"   ✅ Task 1: {task1.title} (assigned to Carol)")
    
    task2 = task_service.create_task(
        project_id=project.id,
        creator_id=alice.id,
        title='Implement frontend',
        description='Build React frontend',
        assignee_id=bob.id,
        priority=TaskPriority.HIGH,
        due_date=datetime.utcnow() + timedelta(days=14)
    )
    print(f"   ✅ Task 2: {task2.title} (assigned to Bob)")
    
    task3 = task_service.create_task(
        project_id=project.id,
        creator_id=alice.id,
        title='Setup backend API',
        description='Create REST API endpoints',
        assignee_id=bob.id,
        priority=TaskPriority.MEDIUM,
        due_date=datetime.utcnow() + timedelta(days=10)
    )
    print(f"   ✅ Task 3: {task3.title} (assigned to Bob)")
    
    task4 = task_service.create_task(
        project_id=project.id,
        creator_id=alice.id,
        title='Deploy to production',
        description='Deploy new website',
        assignee_id=alice.id,
        priority=TaskPriority.URGENT,
        due_date=datetime.utcnow() + timedelta(days=21)
    )
    print(f"   ✅ Task 4: {task4.title} (assigned to Alice)")
    
    return task1, task2, task3, task4


def demo_task_dependencies(session: Session, task1, task2, task3, task4):
    """Demonstrate task dependencies (DAG)"""
    print("\n" + "=" * 60)
    print("Demo: Task Dependencies (DAG)")
    print("=" * 60)
    
    task_service = TaskService(session)
    
    print(f"\n🔗 Setting up dependencies:")
    print(f"   Frontend depends on Design")
    print(f"   Backend depends on Design")
    print(f"   Deploy depends on Frontend AND Backend")
    
    # Task 2 (Frontend) depends on Task 1 (Design)
    task_service.add_dependency(task2.id, task1.id)
    print(f"\n   ✅ {task2.title} → depends on → {task1.title}")
    
    # Task 3 (Backend) depends on Task 1 (Design)
    task_service.add_dependency(task3.id, task1.id)
    print(f"   ✅ {task3.title} → depends on → {task1.title}")
    
    # Task 4 (Deploy) depends on Task 2 (Frontend) and Task 3 (Backend)
    task_service.add_dependency(task4.id, task2.id)
    print(f"   ✅ {task4.title} → depends on → {task2.title}")
    
    task_service.add_dependency(task4.id, task3.id)
    print(f"   ✅ {task4.title} → depends on → {task3.title}")
    
    # Try to create circular dependency (should fail)
    print(f"\n⚠️  Attempting to create circular dependency...")
    print(f"   (Design depends on Deploy - would create cycle)")
    
    try:
        task_service.add_dependency(task1.id, task4.id)
        print("❌ ERROR: Should have failed!")
    except ValueError as e:
        print(f"✅ Correctly rejected: {e}")
    
    # Show dependency tree
    print(f"\n📊 Dependency Analysis:")
    
    print(f"\n   Task: {task4.title}")
    blocking = task_service.get_blocking_tasks(task4.id)
    if blocking:
        print(f"   🔒 Blocked by:")
        for task in blocking:
            print(f"      - {task.title} ({task.status.value})")
    
    print(f"\n   Task: {task1.title}")
    dependents = task_service.get_dependent_tasks(task1.id)
    if dependents:
        print(f"   ⏭️  Blocking:")
        for task in dependents:
            print(f"      - {task.title}")


def demo_workflow(session: Session, task1, task2, task3, task4):
    """Demonstrate task workflow with dependency validation"""
    print("\n" + "=" * 60)
    print("Demo: Task Workflow with Dependencies")
    print("=" * 60)
    
    task_service = TaskService(session)
    
    # Try to start Deploy (should fail - dependencies not done)
    print(f"\n⚠️  Attempting to start '{task4.title}' (has incomplete dependencies)...")
    
    try:
        task_service.update_status(task4.id, TaskStatus.IN_PROGRESS)
        print("❌ ERROR: Should have failed!")
    except ValueError as e:
        print(f"✅ Correctly rejected: {e}")
    
    # Complete tasks in order
    print(f"\n✅ Completing tasks in correct order...")
    
    print(f"\n1️⃣  Completing '{task1.title}'...")
    task_service.update_status(task1.id, TaskStatus.IN_PROGRESS)
    task_service.update_status(task1.id, TaskStatus.DONE)
    print(f"   ✅ Done! Design is complete")
    
    print(f"\n2️⃣  Now Frontend and Backend can start...")
    task_service.update_status(task2.id, TaskStatus.IN_PROGRESS)
    print(f"   ✅ {task2.title} is IN_PROGRESS")
    
    task_service.update_status(task3.id, TaskStatus.IN_PROGRESS)
    print(f"   ✅ {task3.title} is IN_PROGRESS")
    
    print(f"\n3️⃣  Completing Frontend and Backend...")
    task_service.update_status(task2.id, TaskStatus.DONE)
    task_service.update_status(task3.id, TaskStatus.DONE)
    print(f"   ✅ Both complete!")
    
    print(f"\n4️⃣  Now Deploy can start...")
    task_service.update_status(task4.id, TaskStatus.IN_PROGRESS)
    print(f"   ✅ {task4.title} is IN_PROGRESS")
    
    task_service.update_status(task4.id, TaskStatus.DONE)
    print(f"   ✅ {task4.title} is DONE!")
    
    print(f"\n🎉 All tasks completed in correct dependency order!")


def demo_tags_and_queries(session: Session):
    """Demonstrate tags and complex queries"""
    print("\n" + "=" * 60)
    print("Demo: Tags & Queries")
    print("=" * 60)
    
    task_service = TaskService(session)
    
    bob = session.query(User).filter_by(username='bob').first()
    
    # Add tags
    tasks = session.query(Task).all()
    
    print(f"\n🏷️  Adding tags...")
    task_service.add_tag(tasks[0].id, 'design')
    task_service.add_tag(tasks[0].id, 'ui/ux')
    task_service.add_tag(tasks[1].id, 'frontend')
    task_service.add_tag(tasks[1].id, 'react')
    task_service.add_tag(tasks[2].id, 'backend')
    task_service.add_tag(tasks[2].id, 'api')
    print(f"   ✅ Tags added")
    
    # Query Bob's tasks
    print(f"\n📋 Bob's tasks:")
    bob_tasks = task_service.get_user_tasks(bob.id)
    for task in bob_tasks:
        tags = [tt.tag.name for tt in task.tags]
        print(f"   - {task.title}")
        print(f"     Status: {task.status.value}, Priority: {task.priority.value}")
        if tags:
            print(f"     Tags: {', '.join(tags)}")
    
    # Show completed tasks
    print(f"\n✅ Completed tasks:")
    completed = task_service.get_user_tasks(bob.id, status=TaskStatus.DONE)
    for task in completed:
        print(f"   - {task.title} (completed at {task.completed_at})")


def demo_comments(session: Session):
    """Demonstrate task comments"""
    print("\n" + "=" * 60)
    print("Demo: Task Comments")
    print("=" * 60)
    
    task_service = TaskService(session)
    
    alice = session.query(User).filter_by(username='alice').first()
    bob = session.query(User).filter_by(username='bob').first()
    
    task = session.query(Task).first()
    
    print(f"\n💬 Adding comments to '{task.title}'...")
    
    comment1 = task_service.add_comment(
        task_id=task.id,
        author_id=alice.id,
        content="Great work on the designs!"
    )
    print(f"   Alice: '{comment1.content}'")
    
    comment2 = task_service.add_comment(
        task_id=task.id,
        author_id=bob.id,
        content="Thanks! I've updated the color scheme."
    )
    print(f"   Bob: '{comment2.content}'")
    
    print(f"\n📊 Total comments: {len(task.comments)}")


def main():
    """Run all demos"""
    print("=" * 60)
    print("TASK MANAGEMENT SYSTEM - SOLUTION")
    print("=" * 60)
    
    # Create database
    engine = create_engine('sqlite:///task_management_demo.db', echo=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # Setup
        setup_test_data(session)
        
        # Demos
        demo_team_management(session)
        demo_permission_check(session)
        task1, task2, task3, task4 = demo_project_and_tasks(session)
        demo_task_dependencies(session, task1, task2, task3, task4)
        demo_workflow(session, task1, task2, task3, task4)
        demo_tags_and_queries(session)
        demo_comments(session)
    
    print("\n" + "=" * 60)
    print("✅ ALL DEMOS COMPLETE!")
    print("=" * 60)
    print("\n🎓 Key Concepts Demonstrated:")
    print("   ✅ Role-based permissions (team owner/admin/member)")
    print("   ✅ Task dependencies (DAG - no cycles)")
    print("   ✅ Dependency validation (can't start blocked tasks)")
    print("   ✅ Complex Many-to-Many (association objects)")
    print("   ✅ Rich querying (user tasks, overdue, etc.)")
    print("   ✅ Tags and categorization")
    print("\n💾 Database saved to: task_management_demo.db")


if __name__ == "__main__":
    main()

