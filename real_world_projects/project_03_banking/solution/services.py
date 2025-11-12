"""
Banking and Transaction System - Solution
Business Logic Services

This demonstrates:
- ACID-compliant transactions
- Optimistic and pessimistic locking
- Complex transaction logic
- Audit trail
"""

from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from sqlalchemy.exc import IntegrityError
from models import (
    Customer, Account, Transaction, TransactionHold, AuditLog,
    AccountType, TransactionType, TransactionStatus
)
from decimal import Decimal
from datetime import datetime, timedelta
import uuid


class AccountService:
    """Account management"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_account(
        self,
        customer_id: int,
        account_type: AccountType,
        initial_deposit: Decimal = Decimal('0.00'),
        overdraft_limit: Decimal = Decimal('0.00')
    ) -> Account:
        """Create a new account with initial deposit"""
        customer = self.session.get(Customer, customer_id)
        if not customer:
            raise ValueError("Customer not found")
        
        # Generate account number
        account_number = f"{account_type.value[:3]}{customer_id:06d}{len(customer.accounts)+1:03d}"
        
        account = Account(
            customer_id=customer_id,
            account_number=account_number,
            account_type=account_type,
            balance=initial_deposit,
            available_balance=initial_deposit,
            overdraft_limit=overdraft_limit
        )
        
        self.session.add(account)
        self.session.commit()
        
        return account
    
    def freeze_account(self, account_id: int):
        """Freeze an account (no transactions allowed)"""
        account = self.session.get(Account, account_id)
        if not account:
            raise ValueError("Account not found")
        
        account.is_frozen = True
        self.session.commit()
    
    def unfreeze_account(self, account_id: int):
        """Unfreeze an account"""
        account = self.session.get(Account, account_id)
        if not account:
            raise ValueError("Account not found")
        
        account.is_frozen = False
        self.session.commit()


class TransactionService:
    """Transaction processing with ACID compliance"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def _generate_reference_number(self) -> str:
        """Generate unique reference number"""
        return f"TXN-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
    
    def _validate_account(self, account: Account):
        """Validate account can perform transactions"""
        if not account.is_active:
            raise ValueError(f"Account {account.account_number} is not active")
        if account.is_frozen:
            raise ValueError(f"Account {account.account_number} is frozen")
    
    def deposit(
        self,
        account_id: int,
        amount: Decimal,
        description: str = "Deposit"
    ) -> Transaction:
        """
        Deposit money into account
        
        Uses pessimistic locking (SELECT FOR UPDATE)
        """
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        try:
            # Lock account for update
            account = self.session.execute(
                select(Account)
                .where(Account.id == account_id)
                .with_for_update()
            ).scalar_one_or_none()
            
            if not account:
                raise ValueError("Account not found")
            
            self._validate_account(account)
            
            # Record balances before
            balance_before = account.balance
            
            # Create transaction
            transaction = Transaction(
                to_account_id=account_id,
                transaction_type=TransactionType.DEPOSIT,
                amount=amount,
                currency=account.currency,
                status=TransactionStatus.PENDING,
                description=description,
                reference_number=self._generate_reference_number(),
                to_balance_before=balance_before
            )
            
            # Update account balance
            account.balance += amount
            account.available_balance += amount
            account.version += 1
            
            # Record balance after
            transaction.to_balance_after = account.balance
            transaction.status = TransactionStatus.COMPLETED
            transaction.completed_at = datetime.utcnow()
            
            self.session.add(transaction)
            self.session.commit()
            
            return transaction
            
        except Exception as e:
            self.session.rollback()
            raise
    
    def withdraw(
        self,
        account_id: int,
        amount: Decimal,
        description: str = "Withdrawal"
    ) -> Transaction:
        """
        Withdraw money from account
        
        Validates sufficient funds (including overdraft)
        """
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        try:
            # Lock account for update
            account = self.session.execute(
                select(Account)
                .where(Account.id == account_id)
                .with_for_update()
            ).scalar_one_or_none()
            
            if not account:
                raise ValueError("Account not found")
            
            self._validate_account(account)
            
            # Check sufficient funds (including overdraft)
            max_withdrawal = account.available_balance + account.overdraft_limit
            if amount > max_withdrawal:
                raise ValueError(
                    f"Insufficient funds. Available: ${account.available_balance}, "
                    f"Overdraft: ${account.overdraft_limit}"
                )
            
            # Record balances before
            balance_before = account.balance
            
            # Create transaction
            transaction = Transaction(
                from_account_id=account_id,
                transaction_type=TransactionType.WITHDRAWAL,
                amount=amount,
                currency=account.currency,
                status=TransactionStatus.PENDING,
                description=description,
                reference_number=self._generate_reference_number(),
                from_balance_before=balance_before
            )
            
            # Update account balance
            account.balance -= amount
            account.available_balance -= amount
            account.version += 1
            
            # Record balance after
            transaction.from_balance_after = account.balance
            transaction.status = TransactionStatus.COMPLETED
            transaction.completed_at = datetime.utcnow()
            
            self.session.add(transaction)
            self.session.commit()
            
            return transaction
            
        except Exception as e:
            self.session.rollback()
            raise
    
    def transfer(
        self,
        from_account_id: int,
        to_account_id: int,
        amount: Decimal,
        description: str = "Transfer"
    ) -> Transaction:
        """
        Transfer money between accounts - FULLY ATOMIC!
        
        This is the most critical operation:
        - Both accounts must be locked
        - Either both succeed or both fail
        - Perfect demonstration of ACID
        """
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        if from_account_id == to_account_id:
            raise ValueError("Cannot transfer to same account")
        
        try:
            # Lock BOTH accounts (order by ID to prevent deadlocks)
            account_ids = sorted([from_account_id, to_account_id])
            
            accounts = self.session.execute(
                select(Account)
                .where(Account.id.in_(account_ids))
                .with_for_update()
                .order_by(Account.id)
            ).scalars().all()
            
            if len(accounts) != 2:
                raise ValueError("One or both accounts not found")
            
            # Get accounts in correct order
            from_account = next(a for a in accounts if a.id == from_account_id)
            to_account = next(a for a in accounts if a.id == to_account_id)
            
            # Validate both accounts
            self._validate_account(from_account)
            self._validate_account(to_account)
            
            # Check sufficient funds
            max_withdrawal = from_account.available_balance + from_account.overdraft_limit
            if amount > max_withdrawal:
                raise ValueError(
                    f"Insufficient funds in source account. "
                    f"Available: ${from_account.available_balance}"
                )
            
            # Currency check
            if from_account.currency != to_account.currency:
                raise ValueError("Cross-currency transfers not supported")
            
            # Record balances before
            from_balance_before = from_account.balance
            to_balance_before = to_account.balance
            
            # Create transaction
            transaction = Transaction(
                from_account_id=from_account_id,
                to_account_id=to_account_id,
                transaction_type=TransactionType.TRANSFER,
                amount=amount,
                currency=from_account.currency,
                status=TransactionStatus.PENDING,
                description=description,
                reference_number=self._generate_reference_number(),
                from_balance_before=from_balance_before,
                to_balance_before=to_balance_before
            )
            
            # Update balances (ATOMIC!)
            from_account.balance -= amount
            from_account.available_balance -= amount
            from_account.version += 1
            
            to_account.balance += amount
            to_account.available_balance += amount
            to_account.version += 1
            
            # Record balances after
            transaction.from_balance_after = from_account.balance
            transaction.to_balance_after = to_account.balance
            transaction.status = TransactionStatus.COMPLETED
            transaction.completed_at = datetime.utcnow()
            
            self.session.add(transaction)
            self.session.commit()
            
            return transaction
            
        except Exception as e:
            self.session.rollback()
            raise
    
    def reverse_transaction(self, transaction_id: int) -> Transaction:
        """
        Reverse a completed transaction
        
        Creates a new transaction with opposite effect
        """
        try:
            original = self.session.get(Transaction, transaction_id)
            if not original:
                raise ValueError("Transaction not found")
            
            if original.status != TransactionStatus.COMPLETED:
                raise ValueError("Can only reverse completed transactions")
            
            if original.reversed_at:
                raise ValueError("Transaction already reversed")
            
            # Create reversal transaction based on type
            if original.transaction_type == TransactionType.DEPOSIT:
                reversal = self.withdraw(
                    account_id=original.to_account_id,
                    amount=original.amount,
                    description=f"Reversal of {original.reference_number}"
                )
            
            elif original.transaction_type == TransactionType.WITHDRAWAL:
                reversal = self.deposit(
                    account_id=original.from_account_id,
                    amount=original.amount,
                    description=f"Reversal of {original.reference_number}"
                )
            
            elif original.transaction_type == TransactionType.TRANSFER:
                reversal = self.transfer(
                    from_account_id=original.to_account_id,
                    to_account_id=original.from_account_id,
                    amount=original.amount,
                    description=f"Reversal of {original.reference_number}"
                )
            
            else:
                raise ValueError(f"Cannot reverse {original.transaction_type.value} transactions")
            
            # Mark original as reversed
            original.status = TransactionStatus.REVERSED
            original.reversed_at = datetime.utcnow()
            original.reversed_by_transaction_id = reversal.id
            
            self.session.commit()
            
            return reversal
            
        except Exception as e:
            self.session.rollback()
            raise
    
    def get_account_statement(
        self,
        account_id: int,
        start_date: datetime = None,
        end_date: datetime = None
    ):
        """Get account transaction history"""
        query = self.session.query(Transaction).filter(
            or_(
                Transaction.from_account_id == account_id,
                Transaction.to_account_id == account_id
            )
        )
        
        if start_date:
            query = query.filter(Transaction.created_at >= start_date)
        if end_date:
            query = query.filter(Transaction.created_at <= end_date)
        
        return query.order_by(Transaction.created_at.desc()).all()


# Import for or_ function
from sqlalchemy import or_

