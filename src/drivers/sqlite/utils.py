"""SQLite-specific utilities"""

from typing import BinaryIO

from ..sqlite.connection import SQLiteORMConnection
from ...core.exceptions import DriverError


class BlobHandler:
    """Handler for SQLite BLOB operations"""

    def __init__(self, connection: SQLiteORMConnection):
        self.connection = connection

    def open_blob(
            self,
            table: str,
            column: str,
            row: int,
            readonly: bool = False,
            name: str = "main"
    ) -> BinaryIO:
        """Open a BLOB for incremental I/O"""
        if not self.connection.is_connected:
            self.connection.connect()

        raw_conn = self.connection.get_raw_connection()
        if raw_conn is None:
            raise DriverError("Connection is not active")

        try:
            return raw_conn.blobopen(table, column, row, readonly=readonly, name=name)
        except AttributeError:
            # Fallback for standard sqlite3
            raise DriverError("BLOB support requires sqlitelib or SQLite 3.31+")

    def read_blob(self, table: str, column: str, row: int, name: str = "main") -> bytes:
        """Read entire BLOB into memory"""
        with self.open_blob(table, column, row, readonly=True, name=name) as blob:
            return blob.read()

    def write_blob(self, table: str, column: str, row: int, data: bytes, name: str = "main") -> None:
        """Write data to BLOB"""
        with self.open_blob(table, column, row, readonly=False, name=name) as blob:
            blob.write(data)


def create_in_memory_db() -> SQLiteORMConnection:
    """Create an in-memory SQLite database"""
    return SQLiteORMConnection(":memory:")


def backup_database(source: SQLiteORMConnection, target_path: str) -> None:
    """Backup SQLite database to file"""
    if not source.is_connected:
        source.connect()

    target = SQLiteORMConnection(target_path)
    target.connect()

    try:
        source_conn = source.get_raw_connection()
        target_conn = target.get_raw_connection()

        if source_conn and target_conn:
            source_conn.backup(target_conn)
    finally:
        target.close()


def get_sqlite_version() -> str:
    """Get SQLite version"""
    import sqlite3
    return sqlite3.sqlite_version
