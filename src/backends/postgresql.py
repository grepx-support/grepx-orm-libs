"""PostgreSQL backend implementation"""

from typing import List, Optional, Any, Dict, Type

import asyncpg
from .base import DatabaseBackend
from .registry import register_backend
from core.base import Model
from core.query import Query
from dialects.sql_dialect import SQLDialect


@register_backend('postgresql')
@register_backend('postgres')  # Alias
class PostgreSQLBackend(DatabaseBackend):
    """PostgreSQL database backend"""

    def __init__(self):
        if asyncpg is None:
            raise ImportError(
                "asyncpg is required for PostgreSQL backend. "
                "Install it with: pip install asyncpg"
            )
        self.connection: Optional[asyncpg.Connection] = None
        self._dialect = SQLDialect()

    @property
    def backend_name(self) -> str:
        return "postgresql"

    @property
    def dialect(self):
        """Return the dialect for this backend"""
        return self._dialect

    async def connect(self, **connection_params) -> None:
        """Connect to PostgreSQL database"""
        # Build connection string from parameters
        conn_str = self._build_connection_string(connection_params)
        self.connection = await asyncpg.connect(conn_str)

    def _build_connection_string(self, params: Dict[str, Any]) -> str:
        """Build PostgreSQL connection string from parameters"""
        parts = []
        if params.get('username'):
            parts.append(f"user={params['username']}")
        if params.get('password'):
            parts.append(f"password={params['password']}")
        if params.get('host'):
            parts.append(f"host={params['host']}")
        if params.get('port'):
            parts.append(f"port={params['port']}")
        if params.get('database'):
            parts.append(f"database={params['database']}")

        return ' '.join(parts)

    async def disconnect(self) -> None:
        """Disconnect from PostgreSQL database"""
        if self.connection:
            await self.connection.close()

    async def create_table(self, model_class: Type[Model]) -> None:
        """Create a table for the model"""
        sql = self.dialect.create_table_sql(model_class)
        await self.connection.execute(sql)

    async def drop_table(self, model_class: Type[Model]) -> None:
        """Drop a table for the model"""
        sql = self.dialect.drop_table_sql(model_class)
        await self.connection.execute(sql)

    async def insert(self, model: Model) -> Any:
        """Insert a model instance"""
        sql, params = self.dialect.insert_sql(model)
        # Replace ? with $1, $2, etc. for PostgreSQL
        sql = self._convert_placeholders(sql, len(params))
        result = await self.connection.fetchrow(sql, *params)

        # Get the primary key value
        pk_field = next((name for name, field in model._fields.items() if field.primary_key), None)
        if pk_field and result:
            return result[pk_field]
        return None

    def _convert_placeholders(self, sql: str, param_count: int) -> str:
        """Convert ? placeholders to PostgreSQL $1, $2, etc."""
        parts = sql.split('?')
        result = []
        for i, part in enumerate(parts):
            result.append(part)
            if i < len(parts) - 1:
                result.append(f'${i + 1}')
        return ''.join(result)

    async def update(self, model: Model) -> None:
        """Update a model instance"""
        sql, params = self.dialect.update_sql(model)
        sql = self._convert_placeholders(sql, len(params))
        await self.connection.execute(sql, *params)

    async def delete(self, model: Model) -> None:
        """Delete a model instance"""
        sql, params = self.dialect.delete_sql(model)
        sql = self._convert_placeholders(sql, len(params))
        await self.connection.execute(sql, *params)

    async def query_all(self, query: Query) -> List[Model]:
        """Execute query and return all results"""
        sql, params = self.dialect.select_sql(query)
        sql = self._convert_placeholders(sql, len(params))
        rows = await self.connection.fetch(sql, *params)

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
        sql = self._convert_placeholders(sql, len(params))
        result = await self.connection.fetchval(sql, *params)
        return result or 0
    async def list_tables(self) -> List[str]:
        rows = await self.connection.fetch("""
            SELECT tablename
            FROM pg_tables
            WHERE schemaname = 'public'
        """)
        return [r["tablename"] for r in rows]

    async def drop_table_by_name(self, table_name: str) -> None:
        await self.connection.execute(
            f'DROP TABLE IF EXISTS "{table_name}" CASCADE'
        )
