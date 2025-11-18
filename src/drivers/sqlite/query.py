"""SQLite query implementation"""

from typing import Any, List, Optional, Type, Dict
from sqlite3 import Row

from ...core.query import BaseQuery, QueryBuilder, OrderDirection
from ...core.model import BaseModel
from ...core.exceptions import QueryError
from ...core.constants import Operator
from .connection import SQLiteORMConnection


class SQLiteQuery(BaseQuery):
    """SQLite-specific query implementation"""
    
    def _build_where_clause(self) -> tuple:
        """Build WHERE clause from filters"""
        if not self._filters:
            return "", []
        
        conditions = []
        params = []
        
        for filter_obj in self._filters:
            field = filter_obj.field
            op = filter_obj.operator
            value = filter_obj.value
            
            if op == Operator.IS_NULL:
                conditions.append(f"{field} IS NULL")
            elif op == Operator.IS_NOT_NULL:
                conditions.append(f"{field} IS NOT NULL")
            elif op == Operator.IN:
                placeholders = ",".join("?" * len(value))
                conditions.append(f"{field} IN ({placeholders})")
                params.extend(value)
            elif op == Operator.NOT_IN:
                placeholders = ",".join("?" * len(value))
                conditions.append(f"{field} NOT IN ({placeholders})")
                params.extend(value)
            elif op == Operator.BETWEEN:
                conditions.append(f"{field} BETWEEN ? AND ?")
                params.extend(value if isinstance(value, (list, tuple)) else [value, value])
            elif op == Operator.LIKE:
                conditions.append(f"{field} LIKE ?")
                params.append(value)
            else:
                conditions.append(f"{field} {op} ?")
                params.append(value)
        
        where_clause = " AND ".join(conditions)
        return f"WHERE {where_clause}", params
    
    def _build_order_by_clause(self) -> str:
        """Build ORDER BY clause"""
        if not self._order_by:
            return ""
        
        order_parts = [f"{field} {direction.value}" for field, direction in self._order_by]
        return "ORDER BY " + ", ".join(order_parts)
    
    def _build_select_fields(self) -> str:
        """Build SELECT fields clause"""
        if self._select_fields:
            return ", ".join(self._select_fields)
        return "*"
    
    def _build_sql(self) -> tuple[str, list]:
        """Build complete SQL query"""
        table_name = self.model_class._get_table_name()
        select_fields = self._build_select_fields()
        
        sql = f"SELECT {select_fields} FROM {table_name}"
        params = []
        
        where_clause, where_params = self._build_where_clause()
        if where_clause:
            sql += " " + where_clause
            params.extend(where_params)
        
        order_by_clause = self._build_order_by_clause()
        if order_by_clause:
            sql += " " + order_by_clause
        
        if self._limit_value is not None:
            sql += f" LIMIT {self._limit_value}"
        
        if self._offset_value is not None:
            sql += f" OFFSET {self._offset_value}"
        
        return sql, params
    
    def _row_to_model(self, row: Row) -> BaseModel:
        """Convert database row to model instance"""
        # Get field names from model
        fields = self.model_class._get_fields()
        field_names = list(fields.keys())
        
        # Convert row to dict
        if isinstance(row, dict):
            data = row
        elif hasattr(row, 'keys'):
            data = {key: row[key] for key in row.keys()}
        else:
            # Assume tuple/list with positional values
            data = {field_names[i]: row[i] for i in range(min(len(field_names), len(row)))}
        
        return self.model_class.from_dict(data)
    
    def all(self) -> List[BaseModel]:
        """Execute query and return all results"""
        if not self.connection.is_connected:
            self.connection.connect()
        
        sql, params = self._build_sql()
        cursor = self.connection.execute(sql, params)
        rows = cursor.fetchall()
        
        return [self._row_to_model(row) for row in rows]
    
    def first(self) -> Optional[BaseModel]:
        """Execute query and return first result"""
        self.limit(1)
        results = self.all()
        return results[0] if results else None
    
    def count(self) -> int:
        """Execute query and return count"""
        if not self.connection.is_connected:
            self.connection.connect()
        
        table_name = self.model_class._get_table_name()
        where_clause, params = self._build_where_clause()
        
        sql = f"SELECT COUNT(*) FROM {table_name}"
        if where_clause:
            sql += " " + where_clause
        
        cursor = self.connection.execute(sql, params)
        result = cursor.fetchone()
        return result[0] if result else 0
    
    def exists(self) -> bool:
        """Check if any results exist"""
        return self.count() > 0


class SQLiteQueryBuilder(QueryBuilder):
    """SQLite query builder"""
    
    def __init__(self, connection: SQLiteORMConnection):
        super().__init__(connection)
        self.connection = connection
    
    def query(self, model_class: Type[BaseModel]) -> SQLiteQuery:
        """Create a query for a model"""
        return SQLiteQuery(model_class, self.connection)
    
    def create(self, model: BaseModel) -> BaseModel:
        """Create a new record"""
        if not self.connection.is_connected:
            self.connection.connect()
        
        table_name = model._get_table_name()
        fields = model._get_fields()
        
        # Get non-None field values
        data = model.to_dict()
        field_names = [k for k, v in data.items() if v is not None]
        values = [data[k] for k in field_names]
        
        placeholders = ",".join("?" * len(field_names))
        columns = ",".join(field_names)
        
        sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        cursor = self.connection.execute(sql, values)
        
        # Handle auto-increment primary key
        if model._primary_key:
            pk_field = fields[model._primary_key]
            if pk_field.auto_increment:
                last_id = cursor.lastrowid
                setattr(model, model._primary_key, last_id)
        
        self.connection.commit()
        return model
    
    def update(self, model: BaseModel) -> BaseModel:
        """Update an existing record"""
        if not self.connection.is_connected:
            self.connection.connect()
        
        table_name = model._get_table_name()
        fields = model._get_fields()
        
        if not model._primary_key:
            raise QueryError("Model must have a primary key for updates")
        
        pk_field_name = model._primary_key
        pk_value = getattr(model, pk_field_name, None)
        
        if pk_value is None:
            raise QueryError("Primary key value is required for updates")
        
        data = model.to_dict()
        # Remove primary key from update fields
        update_fields = {k: v for k, v in data.items() if k != pk_field_name and v is not None}
        
        if not update_fields:
            return model
        
        set_clause = ", ".join(f"{k} = ?" for k in update_fields.keys())
        sql = f"UPDATE {table_name} SET {set_clause} WHERE {pk_field_name} = ?"
        
        params = list(update_fields.values()) + [pk_value]
        self.connection.execute(sql, params)
        self.connection.commit()
        
        return model
    
    def delete(self, model: BaseModel) -> None:
        """Delete a record"""
        if not self.connection.is_connected:
            self.connection.connect()
        
        table_name = model._get_table_name()
        
        if not model._primary_key:
            raise QueryError("Model must have a primary key for deletes")
        
        pk_field_name = model._primary_key
        pk_value = getattr(model, pk_field_name, None)
        
        if pk_value is None:
            raise QueryError("Primary key value is required for deletes")
        
        sql = f"DELETE FROM {table_name} WHERE {pk_field_name} = ?"
        self.connection.execute(sql, [pk_value])
        self.connection.commit()
    
    def bulk_create(self, models: List[BaseModel]) -> List[BaseModel]:
        """Create multiple records"""
        if not models:
            return []
        
        if not self.connection.is_connected:
            self.connection.connect()
        
        table_name = models[0]._get_table_name()
        fields = models[0]._get_fields()
        
        # Get field names from first model
        data = models[0].to_dict()
        field_names = [k for k, v in data.items() if v is not None]
        
        placeholders = ",".join("?" * len(field_names))
        columns = ",".join(field_names)
        
        sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        # Prepare all values
        all_values = []
        for model in models:
            data = model.to_dict()
            values = [data[k] for k in field_names]
            all_values.append(values)
        
        cursor = self.connection.executemany(sql, all_values)
        
        # Handle auto-increment primary keys
        if models[0]._primary_key:
            pk_field = fields[models[0]._primary_key]
            if pk_field.auto_increment:
                last_id = cursor.lastrowid
                for i, model in enumerate(models):
                    setattr(model, models[0]._primary_key, last_id - len(models) + i + 1)
        
        self.connection.commit()
        return models
    
    def bulk_update(self, models: List[BaseModel]) -> List[BaseModel]:
        """Update multiple records"""
        for model in models:
            self.update(model)
        return models
    
    def bulk_delete(self, models: List[BaseModel]) -> None:
        """Delete multiple records"""
        for model in models:
            self.delete(model)

