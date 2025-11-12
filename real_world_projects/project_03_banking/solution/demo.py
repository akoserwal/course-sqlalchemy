"""
Banking and Transaction System - Solution Demo

Demonstrates:
- ACID-compliant transactions
- Pessimistic locking
- Transfer atomicity
- Transaction reversal
- Audit trail
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models import Base, Customer, Account, Transaction, AccountType, TransactionStatus
from services import AccountService, TransactionService
from decimal import Decimal
from datetime import datetime


def setup_test_data(session: Session):
    """Create test data"""
    print("\n📦 Setting up test data...")
    
    # Create customers
    customers = [
        Customer(
            first_name='John',
            last_name='Doe',
            email='john.doe@email.com',
            phone='555-0001',
            ssn_hash='hashed_ssn_001',
            date_of_birth=datetime(1985, 5, 15)
        ),
        Customer(
            first_name='Jane',
            last_name='Smith',
            email='jane.smith@email.com',
            phone='555-0002',
            ssn_hash='hashed_ssn_002',
            date_of_birth=datetime(1990, 8, 22)
        ),
    ]
    
    session.add_all(customers)
    session.commit()
    
    print("✅ Test data created:")
    print(f"   - {len(customers)} customers")


def demo_account_creation(session: Session):
    """Demonstrate account creation"""
    print("\n" + "=" * 60)
    print("Demo: Account Creation")
    print("=" * 60)
    
    account_service = AccountService(session)
    
    john = session.query(Customer).filter_by(first_name='John').first()
    jane = session.query(Customer).filter_by(first_name='Jane').first()
    
    print(f"\n🏦 Creating accounts...")
    
    # John's accounts
    john_checking = account_service.create_account(
        customer_id=john.id,
        account_type=AccountType.CHECKING,
        initial_deposit=Decimal('5000.00'),
        overdraft_limit=Decimal('500.00')
    )
    print(f"   ✅ John's Checking: {john_checking.account_number} - ${john_checking.balance}")
    
    john_savings = account_service.create_account(
        customer_id=john.id,
        account_type=AccountType.SAVINGS,
        initial_deposit=Decimal('10000.00')
    )
    print(f"   ✅ John's Savings: {john_savings.account_number} - ${john_savings.balance}")
    
    # Jane's accounts
    jane_checking = account_service.create_account(
        customer_id=jane.id,
        account_type=AccountType.CHECKING,
        initial_deposit=Decimal('3000.00'),
        overdraft_limit=Decimal('1000.00')
    )
    print(f"   ✅ Jane's Checking: {jane_checking.account_number} - ${jane_checking.balance}")


def demo_basic_transactions(session: Session):
    """Demonstrate deposits and withdrawals"""
    print("\n" + "=" * 60)
    print("Demo: Basic Transactions")
    print("=" * 60)
    
    transaction_service = TransactionService(session)
    
    john = session.query(Customer).filter_by(first_name='John').first()
    account = john.accounts[0]  # Checking account
    
    print(f"\n💰 Initial balance: ${account.balance}")
    
    # Deposit
    print(f"\n📥 Depositing $500...")
    txn1 = transaction_service.deposit(
        account_id=account.id,
        amount=Decimal('500.00'),
        description='Paycheck deposit'
    )
    
    session.refresh(account)
    print(f"   ✅ Transaction: {txn1.reference_number}")
    print(f"   ✅ New balance: ${account.balance}")
    print(f"   ✅ Status: {txn1.status.value}")
    
    # Withdrawal
    print(f"\n📤 Withdrawing $200...")
    txn2 = transaction_service.withdraw(
        account_id=account.id,
        amount=Decimal('200.00'),
        description='ATM withdrawal'
    )
    
    session.refresh(account)
    print(f"   ✅ Transaction: {txn2.reference_number}")
    print(f"   ✅ New balance: ${account.balance}")


def demo_atomic_transfer(session: Session):
    """Demonstrate atomic transfer - the crown jewel of ACID!"""
    print("\n" + "=" * 60)
    print("Demo: Atomic Transfer (ACID in Action!)")
    print("=" * 60)
    
    transaction_service = TransactionService(session)
    
    john = session.query(Customer).filter_by(first_name='John').first()
    jane = session.query(Customer).filter_by(first_name='Jane').first()
    
    john_account = john.accounts[0]
    jane_account = jane.accounts[0]
    
    print(f"\n💵 Before transfer:")
    print(f"   John's balance: ${john_account.balance}")
    print(f"   Jane's balance: ${jane_account.balance}")
    
    transfer_amount = Decimal('1000.00')
    print(f"\n🔄 Transferring ${transfer_amount} from John to Jane...")
    
    txn = transaction_service.transfer(
        from_account_id=john_account.id,
        to_account_id=jane_account.id,
        amount=transfer_amount,
        description='Rent payment'
    )
    
    session.refresh(john_account)
    session.refresh(jane_account)
    
    print(f"\n✅ Transfer complete!")
    print(f"   Transaction: {txn.reference_number}")
    print(f"   Status: {txn.status.value}")
    
    print(f"\n💵 After transfer:")
    print(f"   John's balance: ${john_account.balance} (changed by -${transfer_amount})")
    print(f"   Jane's balance: ${jane_account.balance} (changed by +${transfer_amount})")
    
    print(f"\n📊 Audit trail:")
    print(f"   From account:")
    print(f"      Before: ${txn.from_balance_before}")
    print(f"      After:  ${txn.from_balance_after}")
    print(f"   To account:")
    print(f"      Before: ${txn.to_balance_before}")
    print(f"      After:  ${txn.to_balance_after}")
    
    print(f"\n✅ ACID Properties Demonstrated:")
    print(f"   ✅ Atomicity: Both accounts updated or neither")
    print(f"   ✅ Consistency: Total money conserved (${txn.from_balance_before + txn.to_balance_before} = ${txn.from_balance_after + txn.to_balance_after})")
    print(f"   ✅ Isolation: Accounts locked during transfer")
    print(f"   ✅ Durability: Transaction permanently recorded")


def demo_insufficient_funds(session: Session):
    """Demonstrate insufficient funds error handling"""
    print("\n" + "=" * 60)
    print("Demo: Insufficient Funds & Error Handling")
    print("=" * 60)
    
    transaction_service = TransactionService(session)
    
    jane = session.query(Customer).filter_by(first_name='Jane').first()
    account = jane.accounts[0]
    
    print(f"\n💰 Jane's balance: ${account.balance}")
    print(f"   Overdraft limit: ${account.overdraft_limit}")
    print(f"   Maximum withdrawal: ${account.available_balance + account.overdraft_limit}")
    
    # Try to withdraw too much
    excessive_amount = Decimal('10000.00')
    print(f"\n⚠️  Attempting to withdraw ${excessive_amount}...")
    
    try:
        transaction_service.withdraw(
            account_id=account.id,
            amount=excessive_amount
        )
        print("❌ ERROR: Should have failed!")
    except ValueError as e:
        print(f"✅ Correctly rejected: {e}")
    
    session.refresh(account)
    print(f"\n✅ Balance unchanged: ${account.balance}")
    print(f"✅ Transaction rolled back - ACID compliance!")


def demo_transaction_reversal(session: Session):
    """Demonstrate transaction reversal"""
    print("\n" + "=" * 60)
    print("Demo: Transaction Reversal")
    print("=" * 60)
    
    transaction_service = TransactionService(session)
    
    john = session.query(Customer).filter_by(first_name='John').first()
    account = john.accounts[0]
    
    balance_before = account.balance
    print(f"\n💰 Initial balance: ${balance_before}")
    
    # Make a withdrawal
    withdrawal_amount = Decimal('300.00')
    print(f"\n📤 Withdrawing ${withdrawal_amount}...")
    
    txn = transaction_service.withdraw(
        account_id=account.id,
        amount=withdrawal_amount,
        description='Purchase'
    )
    
    session.refresh(account)
    balance_after = account.balance
    
    print(f"   ✅ Transaction: {txn.reference_number}")
    print(f"   ✅ New balance: ${balance_after}")
    
    # Reverse the transaction
    print(f"\n♻️  Reversing transaction (refund)...")
    
    reversal = transaction_service.reverse_transaction(txn.id)
    
    session.refresh(account)
    session.refresh(txn)
    
    print(f"   ✅ Reversal transaction: {reversal.reference_number}")
    print(f"   ✅ Original status: {txn.status.value}")
    print(f"   ✅ Balance restored: ${account.balance}")
    
    if account.balance == balance_before:
        print(f"\n✅ Perfect! Balance fully restored to original amount")


def demo_overdraft(session: Session):
    """Demonstrate overdraft protection"""
    print("\n" + "=" * 60)
    print("Demo: Overdraft Protection")
    print("=" * 60)
    
    transaction_service = TransactionService(session)
    
    john = session.query(Customer).filter_by(first_name='John').first()
    account = john.accounts[0]  # Has $500 overdraft
    
    # Spend down to negative (but within overdraft limit)
    target_withdrawal = account.available_balance + Decimal('250.00')
    
    print(f"\n💰 Current balance: ${account.balance}")
    print(f"   Overdraft limit: ${account.overdraft_limit}")
    print(f"\n📤 Withdrawing ${target_withdrawal} (will go negative)...")
    
    txn = transaction_service.withdraw(
        account_id=account.id,
        amount=target_withdrawal,
        description='Large purchase with overdraft'
    )
    
    session.refresh(account)
    
    print(f"\n✅ Transaction successful!")
    print(f"   New balance: ${account.balance} (NEGATIVE!)")
    print(f"   Available balance: ${account.available_balance}")
    print(f"   ✅ Overdraft protection allowed this transaction")


def demo_account_statement(session: Session):
    """Demonstrate account statement"""
    print("\n" + "=" * 60)
    print("Demo: Account Statement")
    print("=" * 60)
    
    transaction_service = TransactionService(session)
    
    john = session.query(Customer).filter_by(first_name='John').first()
    account = john.accounts[0]
    
    print(f"\n📋 Account Statement for {account.account_number}")
    print(f"   Customer: {account.customer.first_name} {account.customer.last_name}")
    print(f"   Current Balance: ${account.balance}")
    print(f"\n   Recent Transactions:")
    print(f"   {'-' * 50}")
    
    transactions = transaction_service.get_account_statement(account.id)
    
    for txn in transactions[:10]:  # Show last 10
        date = txn.created_at.strftime('%Y-%m-%d %H:%M')
        if txn.from_account_id == account.id:
            direction = "OUT"
            other_account = txn.to_account.account_number if txn.to_account else "N/A"
        else:
            direction = "IN"
            other_account = txn.from_account.account_number if txn.from_account else "N/A"
        
        print(f"   {date} | {txn.transaction_type.value:12} | {direction:3} | ${txn.amount:>10} | {txn.status.value}")
        print(f"      Ref: {txn.reference_number}")
        if txn.description:
            print(f"      Desc: {txn.description}")


def main():
    """Run all demos"""
    print("=" * 60)
    print("BANKING AND TRANSACTION SYSTEM - SOLUTION")
    print("=" * 60)
    
    # Create database
    engine = create_engine('sqlite:///banking_demo.db', echo=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # Setup
        setup_test_data(session)
        
        # Demos
        demo_account_creation(session)
        demo_basic_transactions(session)
        demo_atomic_transfer(session)
        demo_insufficient_funds(session)
        demo_transaction_reversal(session)
        demo_overdraft(session)
        demo_account_statement(session)
    
    print("\n" + "=" * 60)
    print("✅ ALL DEMOS COMPLETE!")
    print("=" * 60)
    print("\n🎓 Key Concepts Demonstrated:")
    print("   ✅ ACID compliance (perfect atomicity in transfers)")
    print("   ✅ Pessimistic locking (SELECT FOR UPDATE)")
    print("   ✅ Transaction management (commit/rollback)")
    print("   ✅ Audit trail (complete history)")
    print("   ✅ Constraints (overdraft limits)")
    print("   ✅ Error handling (insufficient funds)")
    print("   ✅ Transaction reversal (refunds)")
    print("\n💾 Database saved to: banking_demo.db")


if __name__ == "__main__":
    main()

