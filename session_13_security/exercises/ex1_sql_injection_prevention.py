"""
Exercise 1: SQL Injection Prevention

Learn to identify and prevent SQL injection vulnerabilities:
- Understand how SQL injection works
- Identify vulnerable code patterns
- Use SQLAlchemy safely
- Recognize when ORM protection isn't enough
- Implement secure alternatives
"""

from sqlalchemy import create_engine, Column, Integer, String, text, select
from sqlalchemy.orm import declarative_base, Session
import os

Base = declarative_base()


class User(Base):
    """User model for security demonstrations"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True)
    email = Column(String(100))
    password_hash = Column(String(200))  # Never store plaintext!
    is_admin = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<User(username='{self.username}', is_admin={self.is_admin})>"


# ============================================================================
# VULNERABLE CODE - SQL INJECTION EXAMPLES
# ============================================================================

def vulnerable_example_1_string_formatting(engine, username):
    """
    VULNERABLE: Using string formatting with user input
    
    Attack: username = "admin' OR '1'='1"
    Result: Query returns all users!
    """
    print("\n🔴 VULNERABLE Example 1: String Formatting")
    print(f"   Input username: {username}")
    
    # NEVER DO THIS!
    dangerous_query = f"SELECT * FROM users WHERE username = '{username}'"
    print(f"   Query: {dangerous_query}")
    
    try:
        with Session(engine) as session:
            result = session.execute(text(dangerous_query))
            users = result.fetchall()
            print(f"   ⚠️  Returned {len(users)} users (should be 1!)")
            for user in users:
                print(f"      - {user}")
    except Exception as e:
        print(f"   Error: {e}")


def vulnerable_example_2_concatenation(engine, user_id):
    """
    VULNERABLE: String concatenation with SQL
    
    Attack: user_id = "1; DROP TABLE users; --"
    Result: Could delete entire table!
    """
    print("\n🔴 VULNERABLE Example 2: String Concatenation")
    print(f"   Input user_id: {user_id}")
    
    # NEVER DO THIS!
    dangerous_query = "SELECT * FROM users WHERE id = " + str(user_id)
    print(f"   Query: {dangerous_query}")
    
    try:
        with Session(engine) as session:
            result = session.execute(text(dangerous_query))
            users = result.fetchall()
            print(f"   ⚠️  Executed potentially dangerous query")
            print(f"   Returned: {users}")
    except Exception as e:
        print(f"   Error (query rejected): {e}")


def vulnerable_example_3_dynamic_table(engine, table_name):
    """
    VULNERABLE: Dynamic table names
    
    Attack: table_name = "users; DROP TABLE users; --"
    SQLAlchemy parameterization doesn't help here!
    """
    print("\n🔴 VULNERABLE Example 3: Dynamic Table Names")
    print(f"   Input table: {table_name}")
    
    # Parameterization doesn't work for table names!
    dangerous_query = f"SELECT * FROM {table_name}"
    print(f"   Query: {dangerous_query}")
    
    try:
        with Session(engine) as session:
            result = session.execute(text(dangerous_query))
            rows = result.fetchall()
            print(f"   ⚠️  Executed query with dynamic table name")
    except Exception as e:
        print(f"   Error: {e}")


# ============================================================================
# SECURE CODE - PROPER PROTECTION
# ============================================================================

def secure_example_1_parameterized(engine, username):
    """
    SECURE: Using parameterized queries
    
    SQLAlchemy automatically escapes parameters
    Even malicious input is treated as a string value
    """
    print("\n✅ SECURE Example 1: Parameterized Query")
    print(f"   Input username: {username}")
    
    # This is SAFE - SQLAlchemy parameterizes :username
    safe_query = text("SELECT * FROM users WHERE username = :username")
    print(f"   Query: SELECT * FROM users WHERE username = :username")
    print(f"   Parameter: {username}")
    
    with Session(engine) as session:
        result = session.execute(safe_query, {"username": username})
        users = result.fetchall()
        print(f"   ✅ Returned {len(users)} users (correct!)")
        for user in users:
            print(f"      - {user}")


def secure_example_2_orm_query(engine, username):
    """
    SECURE: Using ORM queries
    
    ORM automatically uses parameterized queries
    Type-safe and SQL injection proof
    """
    print("\n✅ SECURE Example 2: ORM Query")
    print(f"   Input username: {username}")
    
    with Session(engine) as session:
        # ORM queries are automatically safe
        user = session.query(User).filter(User.username == username).first()
        print(f"   ✅ ORM query is automatically parameterized")
        if user:
            print(f"   Found: {user}")
        else:
            print(f"   User not found")


def secure_example_3_whitelist_table(engine, table_name):
    """
    SECURE: Whitelist for dynamic table names
    
    Since parameterization doesn't work for table names,
    use a whitelist to validate input
    """
    print("\n✅ SECURE Example 3: Table Name Whitelist")
    print(f"   Input table: {table_name}")
    
    # Define allowed tables
    ALLOWED_TABLES = {'users', 'products', 'orders'}
    
    if table_name not in ALLOWED_TABLES:
        print(f"   ⚠️  Table '{table_name}' not in whitelist")
        print(f"   ✅ Rejected malicious input!")
        return
    
    # Safe to use table name now
    query = text(f"SELECT COUNT(*) FROM {table_name}")
    with Session(engine) as session:
        result = session.execute(query)
        count = result.scalar()
        print(f"   ✅ Safely queried table: {count} rows")


# ============================================================================
# EXERCISE 1: Identify Vulnerabilities
# ============================================================================

def exercise_1_identify_vulnerabilities():
    """
    Identify which code snippets are vulnerable to SQL injection
    """
    print("\n=== Exercise 1: Identify Vulnerabilities ===")
    
    examples = [
        {
            "code": "session.query(User).filter(User.username == user_input).first()",
            "vulnerable": False,
            "reason": "ORM query with parameterization"
        },
        {
            "code": "session.execute(text(f'SELECT * FROM users WHERE id = {user_id}'))",
            "vulnerable": True,
            "reason": "String formatting with user input"
        },
        {
            "code": "session.execute(text('SELECT * FROM users WHERE id = :id'), {'id': user_id})",
            "vulnerable": False,
            "reason": "Parameterized query"
        },
        {
            "code": "session.execute(text(f'SELECT * FROM {table_name}'))",
            "vulnerable": True,
            "reason": "Dynamic table name without whitelist"
        },
        {
            "code": "session.query(User).filter(text(f'username = {user_input}')).first()",
            "vulnerable": True,
            "reason": "text() with string formatting"
        }
    ]
    
    print("\n🔍 Review these code examples:")
    for i, ex in enumerate(examples, 1):
        print(f"\n{i}. {ex['code']}")
        print(f"   Vulnerable? {ex['vulnerable']}")
        print(f"   Reason: {ex['reason']}")


# ============================================================================
# EXERCISE 2: Exploit Demonstrations
# ============================================================================

def exercise_2_exploit_demonstrations():
    """
    Demonstrate actual SQL injection attacks
    """
    print("\n=== Exercise 2: Exploit Demonstrations ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create test data
    with Session(engine) as session:
        session.add(User(username="admin", email="admin@example.com", is_admin=1, password_hash="hash1"))
        session.add(User(username="alice", email="alice@example.com", is_admin=0, password_hash="hash2"))
        session.add(User(username="bob", email="bob@example.com", is_admin=0, password_hash="hash3"))
        session.commit()
    
    print("\n1. Authentication Bypass:")
    # Attacker tries: ' OR '1'='1
    vulnerable_example_1_string_formatting(engine, "' OR '1'='1")
    secure_example_1_parameterized(engine, "' OR '1'='1")
    
    print("\n2. Data Extraction:")
    # Attacker tries: admin' UNION SELECT password_hash FROM users --
    malicious_union = "admin' UNION SELECT password_hash, email, 1, 1 FROM users --"
    vulnerable_example_1_string_formatting(engine, malicious_union)
    secure_example_1_parameterized(engine, malicious_union)
    
    print("\n3. Table Name Injection:")
    vulnerable_example_3_dynamic_table(engine, "users; DELETE FROM users")
    secure_example_3_whitelist_table(engine, "users; DELETE FROM users")


# ============================================================================
# EXERCISE 3: Secure Code Patterns
# ============================================================================

def exercise_3_secure_patterns():
    """
    Practice writing secure code
    """
    print("\n=== Exercise 3: Secure Code Patterns ===")
    
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    
    # Create test users
    with Session(engine) as session:
        session.add(User(username="alice", email="alice@example.com"))
        session.commit()
    
    print("\n✅ Pattern 1: ORM Queries (Safest)")
    with Session(engine) as session:
        user = session.query(User).filter_by(username="alice").first()
        print(f"   ORM: {user}")
    
    print("\n✅ Pattern 2: Parameterized text()")
    with Session(engine) as session:
        stmt = text("SELECT * FROM users WHERE username = :name")
        result = session.execute(stmt, {"name": "alice"})
        print(f"   Parameterized: {result.fetchone()}")
    
    print("\n✅ Pattern 3: select() Statement")
    with Session(engine) as session:
        stmt = select(User).where(User.username == "alice")
        user = session.execute(stmt).scalar_one()
        print(f"   select(): {user}")
    
    print("\n💡 Best Practices:")
    print("   1. Prefer ORM queries (safest)")
    print("   2. Use parameterized text() for complex SQL")
    print("   3. Never use string formatting with user input")
    print("   4. Whitelist dynamic table/column names")
    print("   5. Use type checking (Pydantic, etc.)")


# ============================================================================
# EXERCISE 4: Input Validation
# ============================================================================

def exercise_4_input_validation():
    """
    Implement input validation as defense-in-depth
    """
    print("\n=== Exercise 4: Input Validation ===")
    
    import re
    
    def validate_username(username):
        """
        Validate username format
        
        Even with parameterized queries, validation is good practice
        """
        # Check length
        if not (3 <= len(username) <= 50):
            return False, "Username must be 3-50 characters"
        
        # Check format (alphanumeric, underscore, hyphen only)
        if not re.match(r'^[a-zA-Z0-9_-]+$', username):
            return False, "Username contains invalid characters"
        
        return True, "Valid"
    
    def validate_email(email):
        """Validate email format"""
        # Simple email regex
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Invalid email format"
        
        if len(email) > 100:
            return False, "Email too long"
        
        return True, "Valid"
    
    # Test validation
    test_cases = [
        ("alice", validate_username),
        ("bob@example.com", validate_email),
        ("'; DROP TABLE users; --", validate_username),
        ("<script>alert('xss')</script>@evil.com", validate_email),
    ]
    
    print("\n🔍 Testing validation:")
    for value, validator in test_cases:
        valid, message = validator(value)
        status = "✅" if valid else "⚠️"
        print(f"   {status} '{value}': {message}")
    
    print("\n💡 Validation Layers:")
    print("   1. Type checking (int, str, etc.)")
    print("   2. Length limits")
    print("   3. Format validation (regex)")
    print("   4. Business logic validation")
    print("   5. Database constraints (UNIQUE, CHECK)")


# ============================================================================
# EXERCISE 5: Security Checklist
# ============================================================================

def exercise_5_security_checklist():
    """
    Security checklist for SQLAlchemy applications
    """
    print("\n=== Exercise 5: Security Checklist ===")
    
    checklist = [
        ("✅", "Use ORM queries or parameterized text()", "HIGH"),
        ("✅", "Never use string formatting with user input", "CRITICAL"),
        ("✅", "Whitelist dynamic table/column names", "HIGH"),
        ("✅", "Validate all user inputs", "HIGH"),
        ("✅", "Hash passwords (bcrypt, argon2)", "CRITICAL"),
        ("✅", "Use environment variables for credentials", "HIGH"),
        ("✅", "Enable SSL/TLS for database connections", "HIGH"),
        ("✅", "Use principle of least privilege (DB user permissions)", "MEDIUM"),
        ("✅", "Implement audit logging", "MEDIUM"),
        ("✅", "Keep SQLAlchemy updated", "MEDIUM"),
        ("✅", "Use prepared statements", "HIGH"),
        ("✅", "Sanitize error messages (don't leak schema info)", "MEDIUM"),
        ("✅", "Implement rate limiting", "MEDIUM"),
        ("✅", "Regular security audits", "LOW"),
    ]
    
    print("\n🔒 SQLAlchemy Security Checklist:")
    for status, item, priority in checklist:
        print(f"   [{priority:8s}] {status} {item}")
    
    print("\n🎯 Quick Security Audit Questions:")
    questions = [
        "1. Do you ever use string formatting with SQL?",
        "2. Are credentials stored in code or config files?",
        "3. Are passwords hashed (not encrypted or plaintext)?",
        "4. Do you validate user inputs before database queries?",
        "5. Is your database connection encrypted (SSL/TLS)?",
        "6. Do you log security-relevant events?",
        "7. Are your database users following least privilege?",
        "8. Do you keep dependencies updated?",
    ]
    
    for q in questions:
        print(f"   {q}")


# ============================================================================
# REFLECTION QUESTIONS
# ============================================================================

REFLECTION_QUESTIONS = """
1. Why doesn't SQLAlchemy prevent ALL SQL injection?
   Hint: Dynamic table/column names, complex text() usage

2. Is using an ORM sufficient for security?
   Hint: Defense in depth - validation, authentication, authorization

3. What's the difference between parameterized queries and escaping?
   Hint: Parameters are sent separately, escaping modifies the string

4. When might you need to use text() instead of ORM queries?
   Hint: Complex queries, database-specific features, performance

5. How do you securely handle dynamic table/column names?
   Hint: Whitelist, lookup table, validation

6. What are other security concerns beyond SQL injection?
   Hint: Authentication, authorization, encryption, auditing
"""


if __name__ == "__main__":
    print("=" * 60)
    print("Exercise 1: SQL Injection Prevention")
    print("=" * 60)
    
    exercise_1_identify_vulnerabilities()
    exercise_2_exploit_demonstrations()
    exercise_3_secure_patterns()
    exercise_4_input_validation()
    exercise_5_security_checklist()
    
    print("\n" + "=" * 60)
    print("REFLECTION QUESTIONS")
    print("=" * 60)
    print(REFLECTION_QUESTIONS)
    
    print("\n💡 Key Takeaways:")
    print("   • SQL injection is a critical vulnerability")
    print("   • ORMs provide good protection but aren't foolproof")
    print("   • Always use parameterized queries")
    print("   • Whitelist dynamic table/column names")
    print("   • Implement defense-in-depth (validation, etc.)")
    print("   • Never trust user input")
    print("   • Security is a process, not a feature")

