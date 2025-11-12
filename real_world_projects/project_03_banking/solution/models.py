"""
Banking and Transaction System - Solution
Models Definition

This demonstrates:
- Strong ACID compliance
- Optimistic and pessimistic locking
- Audit trail
- Complex constraints
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Numeric, Boolean,
    DateTime, ForeignKey, CheckConstraint, Index, Enum
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
from decimal import Decimal
import enum

Base = declarative_base()


class AccountType(enum.Enum):
    """Account type enum"""
    CHECKING = "CHECKING"
    SAVINGS = "SAVINGS"
    CREDIT = "CREDIT"


class TransactionType(enum.Enum):
    """Transaction type enum"""
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSFER = "TRANSFER"
    FEE = "FEE"
    INTEREST = "INTEREST"


class TransactionStatus(enum.Enum):
    """Transaction status enum"""
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REVERSED = "REVERSED"


class Customer(Base):
    """Customer model"""
    __tablename__ = 'customers'
    
    id = Column(Integer, primary_key=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20))
    ssn_hash = Column(String(255), unique=True, nullable=False)  # Hashed SSN
    date_of_birth = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    accounts = relationship('Account', back_populates='customer', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Customer(name='{self.first_name} {self.last_name}', email='{self.email}')>"


class Account(Base):
    """Bank account with version control for optimistic locking"""
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=False)
    account_number = Column(String(20), unique=True, nullable=False, index=True)
    account_type = Column(Enum(AccountType), nullable=False)
    balance = Column(Numeric(15, 2), nullable=False, default=Decimal('0.00'))
    available_balance = Column(Numeric(15, 2), nullable=False, default=Decimal('0.00'))
    currency = Column(String(3), nullable=False, default='USD')
    is_active = Column(Boolean, default=True)
    is_frozen = Column(Boolean, default=False)
    overdraft_limit = Column(Numeric(15, 2), default=Decimal('0.00'))
    interest_rate = Column(Numeric(5, 4), default=Decimal('0.00'))  # e.g., 0.0250 = 2.50%
    version = Column(Integer, nullable=False, default=0)  # For optimistic locking
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    customer = relationship('Customer', back_populates='accounts')
    transactions_from = relationship(
        'Transaction', 
        foreign_keys='Transaction.from_account_id',
        back_populates='from_account'
    )
    transactions_to = relationship(
        'Transaction',
        foreign_keys='Transaction.to_account_id',
        back_populates='to_account'
    )
    
    # Constraints
    __table_args__ = (
        CheckConstraint('balance >= -overdraft_limit', name='balance_above_overdraft'),
        CheckConstraint('available_balance >= -overdraft_limit', name='available_balance_above_overdraft'),
        CheckConstraint('overdraft_limit >= 0', name='non_negative_overdraft'),
        Index('idx_account_customer', 'customer_id'),
        Index('idx_account_number', 'account_number'),
    )
    
    def __repr__(self):
        return f"<Account(number='{self.account_number}', balance=${self.balance})>"


class Transaction(Base):
    """Transaction record - immutable audit trail"""
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True)
    from_account_id = Column(Integer, ForeignKey('accounts.id'))
    to_account_id = Column(Integer, ForeignKey('accounts.id'))
    transaction_type = Column(Enum(TransactionType), nullable=False)
    amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), nullable=False, default='USD')
    status = Column(Enum(TransactionStatus), nullable=False, default=TransactionStatus.PENDING)
    description = Column(String(500))
    reference_number = Column(String(50), unique=True, nullable=False, index=True)
    
    # Balances after transaction (for audit trail)
    from_balance_before = Column(Numeric(15, 2))
    from_balance_after = Column(Numeric(15, 2))
    to_balance_before = Column(Numeric(15, 2))
    to_balance_after = Column(Numeric(15, 2))
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime)
    reversed_at = Column(DateTime)
    reversed_by_transaction_id = Column(Integer, ForeignKey('transactions.id'))
    
    # Relationships
    from_account = relationship(
        'Account',
        foreign_keys=[from_account_id],
        back_populates='transactions_from'
    )
    to_account = relationship(
        'Account',
        foreign_keys=[to_account_id],
        back_populates='transactions_to'
    )
    reversal_transaction = relationship(
        'Transaction',
        remote_side=[id],
        foreign_keys=[reversed_by_transaction_id]
    )
    
    # Constraints
    __table_args__ = (
        CheckConstraint('amount > 0', name='positive_amount'),
        CheckConstraint(
            '(from_account_id IS NOT NULL) OR (to_account_id IS NOT NULL)',
            name='at_least_one_account'
        ),
        Index('idx_transaction_from', 'from_account_id'),
        Index('idx_transaction_to', 'to_account_id'),
        Index('idx_transaction_reference', 'reference_number'),
        Index('idx_transaction_created', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Transaction(type={self.transaction_type.value}, amount=${self.amount}, status={self.status.value})>"


class TransactionHold(Base):
    """Pending transaction holds (e.g., for credit card authorizations)"""
    __tablename__ = 'transaction_holds'
    
    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey('accounts.id'), nullable=False)
    amount = Column(Numeric(15, 2), nullable=False)
    description = Column(String(500))
    reference_number = Column(String(50), unique=True, nullable=False)
    is_released = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    released_at = Column(DateTime)
    
    # Relationships
    account = relationship('Account')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('amount > 0', name='positive_hold_amount'),
        Index('idx_hold_account', 'account_id'),
        Index('idx_hold_released', 'is_released'),
    )
    
    def __repr__(self):
        return f"<TransactionHold(account_id={self.account_id}, amount=${self.amount})>"


class AuditLog(Base):
    """Comprehensive audit trail"""
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True)
    entity_type = Column(String(50), nullable=False)  # e.g., 'Account', 'Transaction'
    entity_id = Column(Integer, nullable=False)
    action = Column(String(50), nullable=False)  # e.g., 'CREATE', 'UPDATE', 'DELETE'
    user_id = Column(Integer)  # Who performed the action
    old_values = Column(String(2000))  # JSON string of old values
    new_values = Column(String(2000))  # JSON string of new values
    ip_address = Column(String(45))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Indexes
    __table_args__ = (
        Index('idx_audit_entity', 'entity_type', 'entity_id'),
        Index('idx_audit_created', 'created_at'),
    )
    
    def __repr__(self):
        return f"<AuditLog(entity={self.entity_type}:{self.entity_id}, action={self.action})>"


# Database setup
def create_database(database_url='sqlite:///banking.db'):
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

