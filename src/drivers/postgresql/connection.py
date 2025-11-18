"""PostgreSQL connection implementation"""

from typing import Any, Optional
import psycopg2
from psycopg2 import pool, sql
from psycopg2.extensions import connection as PGConnection


class PostgresORMConnection(BaseConnection):
    """PostgreSQL connection for ORM"""

    def __init__(
            self,
            database: str,
            user: Optional[str] = None,
            password: Optional[str] = None,
            host: str = "localhost",
            port: int = 5432,
            autocommit: bool = False,
            **kwargs
    ):
        super().__init__(database, **kwargs)
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.autocommit = autocommit
        self._conn: Optional[PGConnection] = None

    def connect(self) -> None:
        """Establish the PostgreSQL connection"""
        if self._conn is not None:
            return

        try:
            self._conn = psycopg2.connect(
                database=self.database,
                user=self.user,
                password=self.password,
                host=self.host,
                port=self.port,
            )
            self._conn.autocommit = self.autocommit
            self._closed = False
        except Exception as e:
            raise ConnectionError(f"Failed to connect to PostgreSQL database: {e}") from e

    def close(self) -> None:
        """Close the connection"""
        if self._conn is not None:
            self._conn.close()
            self._conn = None
        self._closed = True

    def commit(self) -> None:
        """Commit the current transaction"""
        if not self.is_connected:
            raise ConnectionError("Connection is not active")
        if self._conn:
            self._conn.commit()
            self._in_transaction = False

    def rollback(self) -> None:
        """Roll back the current transaction"""
        if not self.is_connected:
            raise ConnectionError("Connection is not active")
        if self._conn:
            self._conn.rollback()
            self._in_transaction = False

    @property
    def is_connected(self) -> bool:
        """Check if connection is active"""
        return self._conn is not None and not self._closed and self._conn.closed == 0

    @property
    def in_transaction(self) -> bool:
        """Check if a transaction is active"""
        if self._conn:
            return self._conn.status == psycopg2.extensions.STATUS_IN_TRANSACTION
        return False

    def execute(self, sql: str, parameters: Any = None) -> Any:
        """Execute SQL statement"""
        if not self.is_connected:
            self.connect()
        if self._conn:
            cursor = self._conn.cursor()
            cursor.execute(sql, parameters)
            return cursor
        raise ConnectionError("Connection is not active")

    def get_raw_connection(self) -> Optional[PGConnection]:
        """Get the underlying PostgreSQL connection"""
        return self._conn
