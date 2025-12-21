"""Abstract base class for all database backends"""

from abc import ABC, abstractmethod
from typing import List, Optional, Any, Type, TYPE_CHECKING

if TYPE_CHECKING:
    from core.base import Model
    from core.query import Query


class DatabaseBackend(ABC):
    """Abstract base class for all database backends"""
    
    @property
    @abstractmethod
    def backend_name(self) -> str:
        """Return the name of this backend"""
        pass
    
    @property
    @abstractmethod
    def dialect(self):
        """Return the dialect for this backend"""
        pass
    
    @abstractmethod
    async def connect(self, **connection_params) -> None:
        """Connect to the database"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from the database"""
        pass
    
    @abstractmethod
    async def create_table(self, model_class: Type['Model']) -> None:
        """Create a table/collection for the model"""
        pass
    
    @abstractmethod
    async def drop_table(self, model_class: Type['Model']) -> None:
        """Drop a table/collection for the model"""
        pass
    
    @abstractmethod
    async def insert(self, model: 'Model') -> Any:
        """Insert a model instance and return the primary key"""
        pass
    
    @abstractmethod
    async def update(self, model: 'Model') -> None:
        """Update a model instance"""
        pass
    
    @abstractmethod
    async def delete(self, model: 'Model') -> None:
        """Delete a model instance"""
        pass
    
    @abstractmethod
    async def query_all(self, query: 'Query') -> List['Model']:
        """Execute query and return all results"""
        pass
    
    @abstractmethod
    async def query_first(self, query: 'Query') -> Optional['Model']:
        """Execute query and return first result"""
        pass
    
    @abstractmethod
    async def query_count(self, query: 'Query') -> int:
        """Execute query and return count"""
        pass
    
    # Optional hooks for backend-specific optimizations
    async def begin_transaction(self):
        """Begin a transaction (optional)"""
        pass
    
    async def commit_transaction(self):
        """Commit a transaction (optional)"""
        pass
    
    async def rollback_transaction(self):
        """Rollback a transaction (optional)"""
        pass

    @abstractmethod
    async def list_tables(self) -> list[str]:
        """Return a list of tables/collections"""
        pass
