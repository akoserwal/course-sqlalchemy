# Session 13: Security Best Practices

**Duration**: 2-3 hours  
**Difficulty**: Intermediate-Advanced

## 🎯 Learning Objectives

By the end of this session, you will be able to:

- Understand SQL injection and how ORMs protect against it
- Identify when ORM protection is insufficient  
- Implement secure credential management
- Apply input validation and sanitization
- Implement row-level security patterns
- Add audit logging for compliance
- Handle sensitive data securely
- Follow security best practices

---

## 📚 Session Content

### 1. SQL Injection (30 minutes)

**What is SQL Injection?**
```sql
-- Vulnerable code (raw SQL with string concatenation)
query = f"SELECT * FROM users WHERE username = '{user_input}'"

-- Malicious input: ' OR '1'='1
-- Resulting query: SELECT * FROM users WHERE username = '' OR '1'='1'
-- Result: Returns all users!
```

**How SQLAlchemy Protects:**
- Parameterized queries
- Automatic escaping
- Type checking

**When ORMs DON'T Protect:**
- Raw SQL with string formatting
- text() with concatenation
- Dynamic table/column names

---

### 2. Secure Credential Management (20 minutes)

**NEVER:**
- Hardcode credentials in code
- Commit credentials to Git
- Share credentials in plaintext

**DO:**
- Use environment variables
- Use secret management services (Vault, AWS Secrets Manager)
- Use .env files (gitignored)
- Rotate credentials regularly

---

### 3. Input Validation & Sanitization (25 minutes)

**Defense in Depth:**
```python
# Layer 1: Type checking (Pydantic, dataclasses)
# Layer 2: Length limits
# Layer 3: Format validation (regex)
# Layer 4: Business logic validation
# Layer 5: Database constraints
```

---

### 4. Row-Level Security (25 minutes)

**Problem:** User A shouldn't see User B's data

**Solutions:**
- Application-level filtering
- Database views
- PostgreSQL Row-Level Security (RLS)
- Multi-tenancy patterns

---

### 5. Audit Logging (20 minutes)

**What to Log:**
- Who did what, when
- Data changes (before/after)
- Login attempts
- Permission changes

**How:**
- SQLAlchemy events
- Audit tables
- Triggers

---

### 6. Sensitive Data Handling (20 minutes)

**Techniques:**
- Hashing passwords (bcrypt, argon2)
- Encrypting PII
- Masking in logs
- Secure deletion

---

## 🔐 Security Checklist

### Application Level
- ✅ Use parameterized queries
- ✅ Validate all inputs
- ✅ Hash passwords (never store plaintext)
- ✅ Use HTTPS
- ✅ Implement rate limiting
- ✅ Log security events

### Database Level
- ✅ Principle of least privilege
- ✅ Separate read/write users
- ✅ Enable SSL/TLS
- ✅ Regular backups
- ✅ Encrypt at rest

### Code Level
- ✅ No secrets in code
- ✅ Environment-based configuration
- ✅ Security headers
- ✅ CORS configuration
- ✅ SQL injection prevention

---

## 💻 Hands-On Exercises

### Exercise 1: SQL Injection Prevention
Demonstrate vulnerabilities and fixes

### Exercise 2: Secure Credential Management
Use environment variables and secrets

### Exercise 3: Input Validation
Implement validation layers

### Exercise 4: Row-Level Security
Implement multi-tenant data isolation

### Exercise 5: Audit Logging
Track all data modifications

---

## 🚨 Common Vulnerabilities

### 1. SQL Injection
**Risk:** Highest  
**Impact:** Full database compromise  
**Prevention:** Parameterized queries

### 2. Exposed Credentials
**Risk:** High  
**Impact:** Unauthorized access  
**Prevention:** Environment variables

### 3. Missing Input Validation
**Risk:** High  
**Impact:** Data corruption, XSS  
**Prevention:** Validation layers

### 4. No Audit Logging
**Risk:** Medium  
**Impact:** No forensics  
**Prevention:** Comprehensive logging

### 5. Weak Password Storage
**Risk:** Critical  
**Impact:** Account compromise  
**Prevention:** bcrypt/argon2

---

## 📊 Security Maturity Levels

**Level 1: Basic** 🔴
- Using ORM (SQL injection protected)
- Passwords hashed
- Basic validation

**Level 2: Intermediate** 🟡
- Environment-based configuration
- Comprehensive validation
- Audit logging
- Row-level security

**Level 3: Advanced** 🟢
- Secret management service
- Encryption at rest/transit
- Automated security testing
- Compliance frameworks (SOC2, HIPAA)

---

## 🛠️ Tools & Libraries

- **bcrypt / argon2** - Password hashing
- **python-dotenv** - Environment variables
- **cryptography** - Encryption
- **pydantic** - Input validation
- **safety** - Dependency vulnerability scanning
- **bandit** - Security linting

---

## 📚 Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [SQLAlchemy Security](https://docs.sqlalchemy.org/en/14/core/tutorial.html#using-textual-sql)
- [PCI DSS Compliance](https://www.pcisecuritystandards.org/)

---

**Next Session**: [Session 14: Async SQLAlchemy](../session_14_async/README.md) (Optional)
**Previous Session**: [Session 12: Testing with SQLAlchemy](../session_12_testing/README.md)

---

Ready to secure your applications? Let's go! 🔒

