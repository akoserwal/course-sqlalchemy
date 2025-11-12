"""
Exercise 2: Database Exploration - SOLUTION
Duration: 15 minutes
Difficulty: Easy
"""

import sqlite3
from sqlalchemy import create_engine, text


def raw_sql_approach():
    """
    Task 1: Implement CRUD operations using raw sqlite3
    """
    print("\n" + "=" * 60)
    print("Approach 1: Raw SQL with sqlite3")
    print("=" * 60)
    
    # Create connection
    conn = sqlite3.connect('contacts_raw.db')
    cursor = conn.cursor()
    
    # Create table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT
        )
    ''')
    
    # Clear any existing data for clean demo
    cursor.execute('DELETE FROM contacts')
    
    # Insert contacts
    contacts = [
        ("Alice Johnson", "alice@example.com", "555-0101"),
        ("Bob Smith", "bob@example.com", "555-0102"),
        ("Carol White", "carol@example.com", "555-0103")
    ]
    
    cursor.executemany(
        'INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)',
        contacts
    )
    conn.commit()
    print("✅ Inserted 3 contacts")
    
    # Query all contacts
    print("\n📋 All contacts:")
    cursor.execute('SELECT * FROM contacts')
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, Name: {row[1]}, Email: {row[2]}, Phone: {row[3]}")
    
    # Update contact
    cursor.execute(
        'UPDATE contacts SET email = ? WHERE name = ?',
        ('alice.johnson@newmail.com', 'Alice Johnson')
    )
    conn.commit()
    print("\n✅ Updated Alice's email")
    
    # Delete contact
    cursor.execute('DELETE FROM contacts WHERE name = ?', ('Bob Smith',))
    conn.commit()
    print("✅ Deleted Bob Smith")
    
    # Query remaining contacts
    print("\n📋 Remaining contacts:")
    cursor.execute('SELECT * FROM contacts')
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, Name: {row[1]}, Email: {row[2]}, Phone: {row[3]}")
    
    # Close connection
    conn.close()
    print("\n✅ Raw SQL operations complete")


def sqlalchemy_approach():
    """
    Task 2: Implement the same CRUD operations using SQLAlchemy Core
    """
    print("\n" + "=" * 60)
    print("Approach 2: SQLAlchemy Core")
    print("=" * 60)
    
    # Create engine (echo=True shows SQL being executed)
    engine = create_engine('sqlite:///contacts_sqlalchemy.db', echo=False)
    
    with engine.connect() as conn:
        # Create table
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT
            )
        '''))
        
        # Clear existing data
        conn.execute(text('DELETE FROM contacts'))
        conn.commit()
        
        # Insert contacts using parameterized queries
        contacts = [
            {"name": "Alice Johnson", "email": "alice@example.com", "phone": "555-0101"},
            {"name": "Bob Smith", "email": "bob@example.com", "phone": "555-0102"},
            {"name": "Carol White", "email": "carol@example.com", "phone": "555-0103"}
        ]
        
        for contact in contacts:
            conn.execute(
                text("INSERT INTO contacts (name, email, phone) VALUES (:name, :email, :phone)"),
                contact
            )
        conn.commit()
        print("✅ Inserted 3 contacts")
        
        # Query all contacts
        print("\n📋 All contacts:")
        result = conn.execute(text("SELECT * FROM contacts"))
        for row in result:
            print(f"  ID: {row.id}, Name: {row.name}, Email: {row.email}, Phone: {row.phone}")
        
        # Update contact
        conn.execute(
            text("UPDATE contacts SET email = :email WHERE name = :name"),
            {"email": "alice.johnson@newmail.com", "name": "Alice Johnson"}
        )
        conn.commit()
        print("\n✅ Updated Alice's email")
        
        # Delete contact
        conn.execute(
            text("DELETE FROM contacts WHERE name = :name"),
            {"name": "Bob Smith"}
        )
        conn.commit()
        print("✅ Deleted Bob Smith")
        
        # Query remaining contacts
        print("\n📋 Remaining contacts:")
        result = conn.execute(text("SELECT * FROM contacts"))
        for row in result:
            print(f"  ID: {row.id}, Name: {row.name}, Email: {row.email}, Phone: {row.phone}")
    
    print("\n✅ SQLAlchemy operations complete")


def compare_approaches():
    """
    Task 3: Reflect on the differences
    """
    print("\n" + "=" * 60)
    print("Comparison & Analysis")
    print("=" * 60)
    
    print("""
    Q1: Which approach felt more natural to you?
    A: Both are similar since we used SQL in both cases. However, SQLAlchemy's
       parameterized queries with named parameters (:name, :email) are more 
       readable than positional parameters (?, ?).
    
    Q2: Which approach is safer from SQL injection?
    A: Both are safe IF you use parameterized queries. SQLAlchemy makes it
       harder to accidentally write unsafe code. The text() wrapper and named
       parameters encourage safe practices.
    
    Q3: What advantage does parameterized queries give you?
    A: 
       - Protection from SQL injection attacks
       - Clearer code (especially with named parameters)
       - Database can cache query plans for better performance
       - Easier to maintain and debug
    
    Q4: With SQLAlchemy, how easy would it be to switch from SQLite to PostgreSQL?
    A: Very easy! Just change the connection string:
       - SQLite: 'sqlite:///contacts.db'
       - PostgreSQL: 'postgresql://user:pass@localhost/contacts'
       
       The rest of the code remains identical (for most cases).
    
    KEY DIFFERENCES:
    
    | Feature | sqlite3 | SQLAlchemy Core |
    |---------|---------|-----------------|
    | Syntax | Python DB-API | SQLAlchemy API |
    | Parameters | Positional (?) | Named (:param) |
    | Results | Tuples | Row objects with attributes |
    | Database Switching | Hard | Easy |
    | Connection Pooling | Manual | Automatic |
    | Context Managers | Manual | Built-in (with engine.connect()) |
    
    WHEN TO USE EACH:
    - Raw SQL (sqlite3): Quick scripts, SQLite-specific features, learning SQL
    - SQLAlchemy Core: Production apps, database portability, better tooling
    """)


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
    print("Tip: Check your directory - you should see two .db files created")
    print("=" * 60)


if __name__ == "__main__":
    main()

