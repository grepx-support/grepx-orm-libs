"""SQLite backend implementation"""

import sqlite3
from typing import List, Optional, Any, Type

import aiosqlite
from .base import DatabaseBackend
from .registry import register_backend
from core.base import Model
from core.query import Query
from dialects.sql_dialect import SQLDialect


@register_backend('sqlite')
class SQLiteBackend(DatabaseBackend):
    """SQLite database backend"""

    def __init__(self):
        if aiosqlite is None:
            raise ImportError(
                "aiosqlite is required for SQLite backend. "
                "Install it with: pip install aiosqlite"
            )
        self.connection: Optional[aiosqlite.Connection] = None
        self._dialect = SQLDialect()

    @property
    def backend_name(self) -> str:
        return "sqlite"

    @property
    def dialect(self):
        """Return the dialect for this backend"""
        return self._dialect

    async def connect(self, **connection_params) -> None:
        """Connect to SQLite database"""
        database = connection_params.get('database', ':memory:')
        self.connection = await aiosqlite.connect(database)
        self.connection.row_factory = sqlite3.Row

    async def disconnect(self) -> None:
        """Disconnect from SQLite database"""
        if self.connection:
            await self.connection.close()

    async def create_table(self, model_class: Type[Model]) -> None:
        """Create a table for the model"""
        sql = self.dialect.create_table_sql(model_class)
        await self.connection.execute(sql)
        await self.connection.commit()

    async def drop_table(self, model_class: Type[Model]) -> None:
        """Drop a table for the model"""
        sql = self.dialect.drop_table_sql(model_class)
        await self.connection.execute(sql)
        await self.connection.commit()

    async def insert(self, model: Model) -> Any:
        """Insert a model instance"""
        sql, params = self.dialect.insert_sql(model)
        cursor = await self.connection.execute(sql, params)
        await self.connection.commit()

        # Get the last inserted ID
        if any(field.primary_key for field in model._fields.values()):
            return cursor.lastrowid
        return None

    async def update(self, model: Model) -> None:
        """Update a model instance"""
        sql, params = self.dialect.update_sql(model)
        await self.connection.execute(sql, params)
        await self.connection.commit()

    async def delete(self, model: Model) -> None:
        """Delete a model instance"""
        sql, params = self.dialect.delete_sql(model)
        await self.connection.execute(sql, params)
        await self.connection.commit()

    async def query_all(self, query: Query) -> List[Model]:
        """Execute query and return all results"""
        sql, params = self.dialect.select_sql(query)
        cursor = await self.connection.execute(sql, params)
        rows = await cursor.fetchall()

        results = []
        for row in rows:
            data = dict(row)
            results.append(query.model_class(**data))

        return results

    async def query_first(self, query: Query) -> Optional[Model]:
        """Execute query and return first result"""
        query._limit = 1
        results = await self.query_all(query)
        return results[0] if results else None

    async def query_count(self, query: Query) -> int:
        """Execute query and return count"""
        sql, params = self.dialect.count_sql(query)
        cursor = await self.connection.execute(sql, params)
        result = await cursor.fetchone()
        return result[0] if result else 0
    async def list_tables(self) -> List[str]:
        cursor = await self.connection.execute("""
            SELECT name FROM sqlite_master WHERE type='table'
        """)
        rows = await cursor.fetchall()
        return [r[0] for r in rows]

    async def drop_table_by_name(self, table_name: str) -> None:
        await self.connection.execute(
            f'DROP TABLE IF EXISTS "{table_name}"'
        )
        await self.connection.commit()

