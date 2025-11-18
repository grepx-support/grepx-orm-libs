"""PostgreSQL COPY operations"""

from typing import List, Dict, Any, BinaryIO
from io import StringIO

from .connection import PostgresORMConnection
from ...core.exceptions import DriverError


def copy_from(
    connection: PostgresORMConnection,
    table: str,
    source: BinaryIO | StringIO | str,
    columns: List[str] | None = None,
    sep: str = "\t",
    null: str = "\\N"
) -> None:
    """Copy data from file/stream into table"""
    if not connection.is_connected:
        connection.connect()
    
    raw_conn = connection.get_raw_connection()
    if raw_conn is None:
        raise DriverError("Connection is not active")
    
    cursor = raw_conn.cursor()
    
    if isinstance(source, str):
        # File path
        with open(source, 'r') as f:
            if columns:
                cursor.copy_from(f, table, columns=columns, sep=sep, null=null)
            else:
                cursor.copy_from(f, table, sep=sep, null=null)
    else:
        # File-like object
        if columns:
            cursor.copy_from(source, table, columns=columns, sep=sep, null=null)
        else:
            cursor.copy_from(source, table, sep=sep, null=null)
    
    raw_conn.commit()


def copy_to(
    connection: PostgresORMConnection,
    table: str,
    target: BinaryIO | StringIO | str,
    columns: List[str] | None = None,
    sep: str = "\t",
    null: str = "\\N"
) -> None:
    """Copy data from table to file/stream"""
    if not connection.is_connected:
        connection.connect()
    
    raw_conn = connection.get_raw_connection()
    if raw_conn is None:
        raise DriverError("Connection is not active")
    
    cursor = raw_conn.cursor()
    
    if isinstance(target, str):
        # File path
        with open(target, 'w') as f:
            if columns:
                cursor.copy_to(f, table, columns=columns, sep=sep, null=null)
            else:
                cursor.copy_to(f, table, sep=sep, null=null)
    else:
        # File-like object
        if columns:
            cursor.copy_to(target, table, columns=columns, sep=sep, null=null)
        else:
            cursor.copy_to(target, table, sep=sep, null=null)
    
    raw_conn.commit()


def copy_expert(
    connection: PostgresORMConnection,
    sql: str,
    source: BinaryIO | StringIO | str | None = None
) -> None:
    """Execute COPY using expert mode (custom SQL)"""
    if not connection.is_connected:
        connection.connect()
    
    raw_conn = connection.get_raw_connection()
    if raw_conn is None:
        raise DriverError("Connection is not active")
    
    cursor = raw_conn.cursor()
    
    if source is None:
        cursor.copy_expert(sql, StringIO())
    elif isinstance(source, str):
        with open(source, 'r') as f:
            cursor.copy_expert(sql, f)
    else:
        cursor.copy_expert(sql, source)
    
    raw_conn.commit()

