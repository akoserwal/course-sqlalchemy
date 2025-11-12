"""
Exercise 2: Database Exploration
Duration: 15 minutes
Difficulty: Easy

OBJECTIVE:
Learn the difference between working with raw SQL and SQLAlchemy.
Understand engine creation and basic SQL execution.

SCENARIO:
You're building a simple contact management system. You need to:
1. Create a contacts database
2. Insert some contacts
3. Query the contacts
4. Update a contact
5. Delete a contact

Do this FIRST with raw SQL, THEN with SQLAlchemy Core.
"""

import sqlite3
from sqlalchemy import create_engine, text


def raw_sql_approach():
    """
    Task 1: Implement CRUD operations using raw sqlite3
    
    Create a 'contacts' table with:
    - id (INTEGER PRIMARY KEY)
    - name (TEXT NOT NULL)
    - email (TEXT)
    - phone (TEXT)
    """
    print("\n" + "=" * 60)
    print("Approach 1: Raw SQL with sqlite3")
    print("=" * 60)
    
    # TODO: Create connection to 'contacts_raw.db'
    
    # TODO: Create cursor
    
    # TODO: Create the contacts table
    
    # TODO: Insert 3 contacts (use your own names and emails)
    # Example: ("Alice Johnson", "alice@example.com", "555-0101")
    
    # TODO: Commit the changes
    
    # TODO: Query all contacts and print them
    # Format: "ID: 1, Name: Alice Johnson, Email: alice@example.com, Phone: 555-0101"
    
    # TODO: Update one contact's email
    
    # TODO: Delete one contact
    
    # TODO: Query and print remaining contacts
    
    # TODO: Close connection
    
    print("✅ Raw SQL operations complete")


def sqlalchemy_approach():
    """
    Task 2: Implement the same CRUD operations using SQLAlchemy Core
    
    Use the same table structure as above.
    Notice the differences in approach!
    """
    print("\n" + "=" * 60)
    print("Approach 2: SQLAlchemy Core")
    print("=" * 60)
    
    # TODO: Create engine for 'contacts_sqlalchemy.db'
    # Hint: engine = create_engine('sqlite:///contacts_sqlalchemy.db', echo=True)
    
    # TODO: Create connection using: with engine.connect() as conn:
    
    # TODO: Create the contacts table using text() and conn.execute()
    
    # TODO: Insert 3 contacts using parameterized queries
    # Hint: conn.execute(text("INSERT INTO contacts (name, email, phone) VALUES (:name, :email, :phone)"),
    #                    {"name": "Alice", "email": "alice@example.com", "phone": "555-0101"})
    
    # TODO: Commit using conn.commit()
    
    # TODO: Query all contacts
    # Hint: result = conn.execute(text("SELECT * FROM contacts"))
    #       for row in result:
    #           print(row)
    
    # TODO: Update one contact
    
    # TODO: Delete one contact
    
    # TODO: Query and print remaining contacts
    
    print("✅ SQLAlchemy operations complete")


def compare_approaches():
    """
    Task 3: Reflect on the differences
    
    Write your observations as comments below
    """
    print("\n" + "=" * 60)
    print("Comparison")
    print("=" * 60)
    
    # TODO: Answer these questions as comments:
    
    # Q1: Which approach felt more natural to you?
    # A: 
    
    # Q2: Which approach is safer from SQL injection?
    # A: 
    
    # Q3: What advantage does parameterized queries give you?
    # A: 
    
    # Q4: With SQLAlchemy, how easy would it be to switch from SQLite to PostgreSQL?
    # A: 
    
    pass


def main():
    """Run all exercises"""
    print("=" * 60)
    print("Exercise 2: Database Exploration")
    print("=" * 60)
    
    raw_sql_approach()
    sqlalchemy_approach()
    compare_approaches()
    
    print("\n" + "=" * 60)
    print("✅ Exercise Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()

