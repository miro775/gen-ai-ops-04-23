"""
Unit tests for AccountService.

Tests cover:
- Happy paths (normal account operations)
- Error paths (exception handling)
- Edge cases (boundary conditions)
- Transaction recording (data integrity)
"""

import pytest
from unittest.mock import MagicMock, Mock, call

from app.models.transaction import Transaction
from app.services.account_service import AccountService


class DummyAccount:
    """Mock account object for testing."""
    def __init__(self, account_id: int = 1, balance: int = 1000, name: str = "Test Account"):
        self.id = account_id
        self.balance = balance
        self.name = name


# ==============================================================================
# HAPPY PATH TESTS: Normal operations
# ==============================================================================

class TestGetAccountByIdHappyPath:
    """Tests for successful account retrieval."""

    def test_get_account_by_id_returns_existing_account(self):
        """Should return the account when it exists."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        account = DummyAccount(account_id=1, balance=1000)
        repo.get_by_id.return_value = account

        service = AccountService(repo, tx_repo)

        # Act
        result = service.get_account_by_id(1)

        # Assert
        assert result is account
        repo.get_by_id.assert_called_once_with(1)

    def test_get_account_by_id_calls_repository_with_correct_id(self):
        """Should pass the correct account ID to the repository."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.get_by_id.return_value = DummyAccount(account_id=42)

        service = AccountService(repo, tx_repo)

        # Act
        service.get_account_by_id(42)

        # Assert
        repo.get_by_id.assert_called_once_with(42)


class TestTransferMoneyHappyPath:
    """Tests for successful money transfers between accounts."""

    def test_transfer_money_debits_source_and_credits_target(self):
        """Should call withdraw on source and deposit on target account."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.transfer_money(from_account_id=1, to_account_id=2, amount=100)

        # Assert
        repo.withdraw_money.assert_called_once_with(1, 100)
        repo.deposit_money.assert_called_once_with(2, 100)

    def test_transfer_money_creates_transaction_record(self):
        """Should record the transfer in transaction history."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.transfer_money(from_account_id=1, to_account_id=2, amount=100)

        # Assert
        tx_repo.create.assert_called_once()
        created_tx = tx_repo.create.call_args[0][0]
        assert created_tx.source_account_id == 1
        assert created_tx.target_account_id == 2
        assert created_tx.amount == 100

    def test_transfer_money_uses_database_transaction(self):
        """Should use session transaction for atomicity."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        mock_transaction = MagicMock()
        repo.session.begin.return_value = mock_transaction

        service = AccountService(repo, tx_repo)

        # Act
        service.transfer_money(from_account_id=1, to_account_id=2, amount=100)

        # Assert
        repo.session.begin.assert_called_once()
        mock_transaction.__enter__.assert_called_once()
        mock_transaction.__exit__.assert_called_once()

    def test_transfer_money_with_various_amounts(self):
        """Should handle transfers of different amounts."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act & Assert
        for amount in [1, 50, 1000, 10000]:
            repo.reset_mock()
            tx_repo.reset_mock()

            service.transfer_money(from_account_id=1, to_account_id=2, amount=amount)

            repo.withdraw_money.assert_called_once_with(1, amount)
            repo.deposit_money.assert_called_once_with(2, amount)


class TestWithdrawMoneyHappyPath:
    """Tests for successful withdrawals."""

    def test_withdraw_money_calls_repository_withdraw(self):
        """Should call repository withdraw method with correct parameters."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.withdraw_money(account_id=1, amount=50)

        # Assert
        repo.withdraw_money.assert_called_once_with(1, 50)

    def test_withdraw_money_creates_transaction_record(self):
        """Should record the withdrawal in transaction history."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.withdraw_money(account_id=1, amount=50)

        # Assert
        tx_repo.create.assert_called_once()
        created_tx = tx_repo.create.call_args[0][0]
        assert created_tx.source_account_id == 1
        assert created_tx.target_account_id is None
        assert created_tx.amount == 50


class TestDepositMoneyHappyPath:
    """Tests for successful deposits."""

    def test_deposit_money_calls_repository_deposit(self):
        """Should call repository deposit method with correct parameters."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.deposit_money(account_id=1, amount=75)

        # Assert
        repo.deposit_money.assert_called_once_with(1, 75)

    def test_deposit_money_creates_transaction_record(self):
        """Should record the deposit in transaction history."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.deposit_money(account_id=1, amount=75)

        # Assert
        tx_repo.create.assert_called_once()
        created_tx = tx_repo.create.call_args[0][0]
        assert created_tx.source_account_id is None
        assert created_tx.target_account_id == 1
        assert created_tx.amount == 75


# ==============================================================================
# ERROR PATH TESTS: Exception handling
# ==============================================================================

class TestGetAccountByIdErrorPath:
    """Tests for error scenarios during account retrieval."""

    def test_get_account_by_id_returns_none_when_account_not_found(self):
        """Should return None when account does not exist."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.get_by_id.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        result = service.get_account_by_id(999)

        # Assert
        assert result is None

    def test_get_account_by_id_propagates_repository_exception(self):
        """Should raise exception if repository fails."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.get_by_id.side_effect = Exception("Database connection failed")

        service = AccountService(repo, tx_repo)

        # Act & Assert
        with pytest.raises(Exception, match="Database connection failed"):
            service.get_account_by_id(1)


class TestTransferMoneyErrorPath:
    """Tests for error scenarios during transfers."""

    def test_transfer_money_raises_exception_on_withdraw_failure(self):
        """Should raise exception if withdrawal fails (e.g., insufficient balance)."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.withdraw_money.side_effect = ValueError("Insufficient balance")

        service = AccountService(repo, tx_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="Insufficient balance"):
            service.transfer_money(from_account_id=1, to_account_id=2, amount=100)

    def test_transfer_money_raises_exception_on_deposit_failure(self):
        """Should raise exception if deposit fails."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.withdraw_money.return_value = None
        repo.deposit_money.side_effect = ValueError("Account locked")

        service = AccountService(repo, tx_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="Account locked"):
            service.transfer_money(from_account_id=1, to_account_id=2, amount=100)

    def test_transfer_money_raises_exception_on_transaction_creation_failure(self):
        """Should raise exception if transaction record creation fails."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        tx_repo.create.side_effect = Exception("Transaction record creation failed")

        service = AccountService(repo, tx_repo)

        # Act & Assert
        with pytest.raises(Exception, match="Transaction record creation failed"):
            service.transfer_money(from_account_id=1, to_account_id=2, amount=100)

    def test_transfer_money_transaction_rolled_back_on_error(self):
        """Should rollback transaction on error."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        mock_transaction = MagicMock()
        repo.session.begin.return_value = mock_transaction
        repo.withdraw_money.side_effect = ValueError("Insufficient balance")

        service = AccountService(repo, tx_repo)

        # Act
        try:
            service.transfer_money(from_account_id=1, to_account_id=2, amount=100)
        except ValueError:
            pass

        # Assert - __exit__ should be called with exception info
        mock_transaction.__exit__.assert_called_once()


class TestWithdrawMoneyErrorPath:
    """Tests for error scenarios during withdrawals."""

    def test_withdraw_money_raises_exception_on_repository_failure(self):
        """Should raise exception if repository withdrawal fails."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.withdraw_money.side_effect = ValueError("Insufficient balance")

        service = AccountService(repo, tx_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="Insufficient balance"):
            service.withdraw_money(account_id=1, amount=50)

    def test_withdraw_money_raises_exception_on_transaction_creation_failure(self):
        """Should raise exception if transaction record creation fails."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        tx_repo.create.side_effect = Exception("Transaction record creation failed")

        service = AccountService(repo, tx_repo)

        # Act & Assert
        with pytest.raises(Exception, match="Transaction record creation failed"):
            service.withdraw_money(account_id=1, amount=50)


class TestDepositMoneyErrorPath:
    """Tests for error scenarios during deposits."""

    def test_deposit_money_raises_exception_on_repository_failure(self):
        """Should raise exception if repository deposit fails."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.deposit_money.side_effect = Exception("Account not found")

        service = AccountService(repo, tx_repo)

        # Act & Assert
        with pytest.raises(Exception, match="Account not found"):
            service.deposit_money(account_id=999, amount=75)

    def test_deposit_money_raises_exception_on_transaction_creation_failure(self):
        """Should raise exception if transaction record creation fails."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        tx_repo.create.side_effect = Exception("Transaction record creation failed")

        service = AccountService(repo, tx_repo)

        # Act & Assert
        with pytest.raises(Exception, match="Transaction record creation failed"):
            service.deposit_money(account_id=1, amount=75)


# ==============================================================================
# EDGE CASE TESTS: Boundary conditions
# ==============================================================================

class TestEdgeCases:
    """Tests for boundary conditions and edge cases."""

    def test_transfer_zero_amount(self):
        """Should handle transfer of zero amount."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.transfer_money(from_account_id=1, to_account_id=2, amount=0)

        # Assert
        repo.withdraw_money.assert_called_once_with(1, 0)
        repo.deposit_money.assert_called_once_with(2, 0)

    def test_transfer_large_amount(self):
        """Should handle transfer of large amounts."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        large_amount = 999999999
        service.transfer_money(from_account_id=1, to_account_id=2, amount=large_amount)

        # Assert
        repo.withdraw_money.assert_called_once_with(1, large_amount)
        repo.deposit_money.assert_called_once_with(2, large_amount)
        created_tx = tx_repo.create.call_args[0][0]
        assert created_tx.amount == large_amount

    def test_transfer_to_same_account(self):
        """Should allow transfer to the same account (business logic edge case)."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act - Note: This should be validated at the API layer
        service.transfer_money(from_account_id=1, to_account_id=1, amount=100)

        # Assert
        repo.withdraw_money.assert_called_once_with(1, 100)
        repo.deposit_money.assert_called_once_with(1, 100)

    def test_withdraw_zero_amount(self):
        """Should handle withdrawal of zero amount."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.withdraw_money(account_id=1, amount=0)

        # Assert
        repo.withdraw_money.assert_called_once_with(1, 0)

    def test_deposit_zero_amount(self):
        """Should handle deposit of zero amount."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.deposit_money(account_id=1, amount=0)

        # Assert
        repo.deposit_money.assert_called_once_with(1, 0)


# ==============================================================================
# INTEGRATION TESTS (Mocking Repositories): Data Integrity
# ==============================================================================

class TestTransactionRecording:
    """Tests to verify that transactions are properly recorded."""

    def test_transfer_creates_transaction_with_correct_fields(self):
        """Should create a transaction with all required fields."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.transfer_money(from_account_id=5, to_account_id=10, amount=250)

        # Assert
        created_tx = tx_repo.create.call_args[0][0]
        assert isinstance(created_tx, Transaction)
        assert created_tx.source_account_id == 5
        assert created_tx.target_account_id == 10
        assert created_tx.amount == 250

    def test_withdraw_creates_transaction_without_target(self):
        """Should create a withdrawal transaction without a target account."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.withdraw_money(account_id=5, amount=100)

        # Assert
        created_tx = tx_repo.create.call_args[0][0]
        assert created_tx.source_account_id == 5
        assert created_tx.target_account_id is None
        assert created_tx.amount == 100

    def test_deposit_creates_transaction_without_source(self):
        """Should create a deposit transaction without a source account."""
        # Setup
        repo = Mock()
        tx_repo = Mock()
        repo.session = MagicMock()
        repo.session.begin.return_value.__enter__.return_value = None
        repo.session.begin.return_value.__exit__.return_value = None

        service = AccountService(repo, tx_repo)

        # Act
        service.deposit_money(account_id=5, amount=100)

        # Assert
        created_tx = tx_repo.create.call_args[0][0]
        assert created_tx.source_account_id is None
        assert created_tx.target_account_id == 5
        assert created_tx.amount == 100
