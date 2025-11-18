"""Base query builder classes"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple, Type, Iterator
from enum import Enum

from .exceptions import QueryError
from .constants import Operator
from .model import BaseModel


class OrderDirection(Enum):
    """Query ordering direction"""
    ASC = "ASC"
    DESC = "DESC"


class Filter:
    """Query filter condition"""

    def __init__(self, field: str, operator: str, value: Any):
        self.field = field
        self.operator = operator
        self.value = value

    def __repr__(self) -> str:
        return f"Filter({self.field} {self.operator} {self.value!r})"


class BaseQuery(ABC):
    """Abstract base class for query builders"""

    def __init__(self, model_class: Type[BaseModel], connection: Any):
        self.model_class = model_class
        self.connection = connection
        self._filters: List[Filter] = []
        self._order_by: List[Tuple[str, OrderDirection]] = []
        self._limit_value: Optional[int] = None
        self._offset_value: Optional[int] = None
        self._select_fields: Optional[List[str]] = None
        self._joins: List[Dict[str, Any]] = []

    def filter(self, field: str, operator: str = Operator.EQ, value: Any = None) -> 'BaseQuery':
        """Add a filter condition"""
        if value is None and operator == Operator.EQ:
            raise QueryError("Value required for filter")
        self._filters.append(Filter(field, operator, value))
        return self

    def where(self, **kwargs) -> 'BaseQuery':
        """Add WHERE conditions using keyword arguments"""
        for field, value in kwargs.items():
            self.filter(field, Operator.EQ, value)
        return self

    def order_by(self, field: str, direction: OrderDirection = OrderDirection.ASC) -> 'BaseQuery':
        """Add ordering"""
        self._order_by.append((field, direction))
        return self

    def limit(self, count: int) -> 'BaseQuery':
        """Set result limit"""
        self._limit_value = count
        return self

    def offset(self, count: int) -> 'BaseQuery':
        """Set result offset"""
        self._offset_value = count
        return self

    def select(self, *fields: str) -> 'BaseQuery':
        """Specify fields to select"""
        self._select_fields = list(fields)
        return self

    @abstractmethod
    def all(self) -> List[BaseModel]:
        """Execute query and return all results"""
        pass

    @abstractmethod
    def first(self) -> Optional[BaseModel]:
        """Execute query and return first result"""
        pass

    @abstractmethod
    def count(self) -> int:
        """Execute query and return count"""
        pass

    @abstractmethod
    def exists(self) -> bool:
        """Check if any results exist"""
        pass

    def __iter__(self) -> Iterator[BaseModel]:
        """Make query iterable"""
        return iter(self.all())

    def __getitem__(self, key):
        """Support slicing"""
        if isinstance(key, slice):
            if key.start is not None:
                self.offset(key.start)
            if key.stop is not None:
                self.limit(key.stop - (key.start or 0))
            return self.all()
        raise TypeError("Query indices must be slices")


class QueryBuilder:
    """Query builder factory"""

    def __init__(self, connection: Any):
        self.connection = connection

    def query(self, model_class: Type[BaseModel]) -> BaseQuery:
        """Create a query for a model"""
        # This will be implemented by driver-specific query classes
        raise NotImplementedError("Must be implemented by driver")

    def create(self, model: BaseModel) -> BaseModel:
        """Create a new record"""
        raise NotImplementedError("Must be implemented by driver")

    def update(self, model: BaseModel) -> BaseModel:
        """Update an existing record"""
        raise NotImplementedError("Must be implemented by driver")

    def delete(self, model: BaseModel) -> None:
        """Delete a record"""
        raise NotImplementedError("Must be implemented by driver")

    def bulk_create(self, models: List[BaseModel]) -> List[BaseModel]:
        """Create multiple records"""
        raise NotImplementedError("Must be implemented by driver")

    def bulk_update(self, models: List[BaseModel]) -> List[BaseModel]:
        """Update multiple records"""
        raise NotImplementedError("Must be implemented by driver")

    def bulk_delete(self, models: List[BaseModel]) -> None:
        """Delete multiple records"""
        raise NotImplementedError("Must be implemented by driver")
