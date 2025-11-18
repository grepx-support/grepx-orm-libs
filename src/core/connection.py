"""Base connection and session classes"""

from abc import ABC, abstractmethod
from typing import ContextManager

from .exceptions import ConnectionError, TransactionError


class BaseConnection(ABC):
    """Abstract base class for database connections"""

    def __init__(self, database: str, **kwargs):
        self.database = database
        self._closed = False
        self._in_transaction = False

    @abstractmethod
    def connect(self) -> None:
        """Establish the database connection"""
        pass

    @abstractmethod
    def close(self) -> None:
        """Close the connection"""
        pass

    @abstractmethod
    def commit(self) -> None:
        """Commit the current transaction"""
        pass

    @abstractmethod
    def rollback(self) -> None:
        """Roll back the current transaction"""
        pass

    @property
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if connection is active"""
        pass

    @property
    def in_transaction(self) -> bool:
        """Check if a transaction is active"""
        return self._in_transaction

    @property
    def closed(self) -> bool:
        """Check if connection is closed"""
        return self._closed

    def __enter__(self) -> 'BaseConnection':
        """Context manager entry"""
        if not self.is_connected:
            self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit"""
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        # Note: Don't auto-close in __exit__ - let user manage lifecycle

    def __del__(self):
        """Cleanup on deletion"""
        if not self._closed:
            try:
                self.close()
            except:
                pass


class Session(ContextManager):
    """Database session for managing transactions and queries"""

    def __init__(self, connection: BaseConnection, autocommit: bool = False):
        self.connection = connection
        self.autocommit = autocommit
        self._active = False

    def begin(self) -> None:
        """Begin a transaction"""
        if not self.connection.is_connected:
            raise ConnectionError("Connection is not active")
        if self._active:
            raise TransactionError("Session already has an active transaction")
        self._active = True

    def commit(self) -> None:
        """Commit the current transaction"""
        if not self._active:
            raise TransactionError("No active transaction to commit")
        self.connection.commit()
        self._active = False

    def rollback(self) -> None:
        """Roll back the current transaction"""
        if self._active:
            self.connection.rollback()
            self._active = False

    @property
    def is_active(self) -> bool:
        """Check if session has an active transaction"""
        return self._active

    def __enter__(self) -> 'Session':
        """Context manager entry"""
        if not self.autocommit:
            self.begin()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit"""
        if self._active:
            if exc_type is None:
                self.commit()
            else:
                self.rollback()


class Transaction(ContextManager):
    """Transaction context manager"""

    def __init__(self, connection: BaseConnection):
        self.connection = connection
        self._started = False

    def __enter__(self) -> 'Transaction':
        """Begin transaction"""
        if not self.connection.is_connected:
            raise ConnectionError("Connection is not active")
        if self.connection.in_transaction:
            raise TransactionError("Transaction already in progress")
        self.connection._in_transaction = True
        self._started = True
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """End transaction"""
        if self._started:
            if exc_type is None:
                self.connection.commit()
            else:
                self.connection.rollback()
            self.connection._in_transaction = False
            self._started = False
