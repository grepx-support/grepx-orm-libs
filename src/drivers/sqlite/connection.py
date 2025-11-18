"""SQLite connection implementation"""

from typing import Any, Optional


class SQLiteORMConnection(BaseConnection):
    """SQLite connection for ORM"""

    def __init__(
            self,
            database: str,
            timeout: float = 5.0,
            detect_types: int = 0,
            isolation_level: Optional[str] = None,
            check_same_thread: bool = True,
            cached_statements: int = 128,
            uri: bool = False,
            autocommit: bool = False,
            **kwargs
    ):
        super().__init__(database, **kwargs)
        self.timeout = timeout
        self.detect_types = detect_types
        self.isolation_level = isolation_level
        self.check_same_thread = check_same_thread
        self.cached_statements = cached_statements
        self.uri = uri
        self.autocommit = autocommit
        self._conn: Optional[SQLiteConnection] = None

    def connect(self) -> None:
        """Establish the SQLite connection"""
        if self._conn is not None:
            return

        try:
            self._conn = sqlite_connect(
                self.database,
                timeout=self.timeout,
                detect_types=self.detect_types,
                isolation_level=self.isolation_level,
                check_same_thread=self.check_same_thread,
                cached_statements=self.cached_statements,
                uri=self.uri,
            )

            if self.autocommit:
                self._conn.isolation_level = None

            self._closed = False
        except Exception as e:
            raise ConnectionError(f"Failed to connect to SQLite database: {e}") from e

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
        return self._conn is not None and not self._closed

    @property
    def in_transaction(self) -> bool:
        """Check if a transaction is active"""
        if self._conn:
            return getattr(self._conn, 'in_transaction', False)
        return False

    def execute(self, sql: str, parameters: Any = ()) -> Any:
        """Execute SQL statement"""
        if not self.is_connected:
            self.connect()
        if self._conn:
            return self._conn.execute(sql, parameters)
        raise ConnectionError("Connection is not active")

    def executemany(self, sql: str, seq_of_parameters: list) -> Any:
        """Execute SQL statement multiple times"""
        if not self.is_connected:
            self.connect()
        if self._conn:
            return self._conn.executemany(sql, seq_of_parameters)
        raise ConnectionError("Connection is not active")

    def executescript(self, sql_script: str) -> Any:
        """Execute SQL script"""
        if not self.is_connected:
            self.connect()
        if self._conn:
            return self._conn.executescript(sql_script)
        raise ConnectionError("Connection is not active")

    def get_raw_connection(self) -> Optional[SQLiteConnection]:
        """Get the underlying SQLite connection"""
        return self._conn
