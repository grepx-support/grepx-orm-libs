"""Type adapters and converters for ORM"""

from typing import Any, Callable, Dict, Type, Optional
from datetime import date, datetime
from decimal import Decimal
import uuid
import json


class TypeAdapter:
    """Base class for type adapters (Python -> DB)"""
    
    def adapt(self, value: Any) -> Any:
        """Convert Python value to database-compatible value"""
        raise NotImplementedError


class TypeConverter:
    """Base class for type converters (DB -> Python)"""
    
    def convert(self, value: Any) -> Any:
        """Convert database value to Python value"""
        raise NotImplementedError


class TypeRegistry:
    """Registry for type adapters and converters"""
    
    def __init__(self):
        self._adapters: Dict[Type, Callable] = {}
        self._converters: Dict[str, Callable] = {}
        self._register_defaults()
    
    def _register_defaults(self):
        """Register default type adapters and converters"""
        # Date/DateTime adapters
        self.register_adapter(date, lambda d: d.isoformat())
        self.register_adapter(datetime, lambda dt: dt.isoformat())
        self.register_adapter(Decimal, str)
        self.register_adapter(uuid.UUID, str)
        
        # JSON adapter
        self.register_adapter(dict, json.dumps)
        self.register_adapter(list, json.dumps)
        
        # Date/DateTime converters
        self.register_converter("DATE", lambda s: date.fromisoformat(s.decode() if isinstance(s, bytes) else s))
        self.register_converter("TIMESTAMP", lambda s: datetime.fromisoformat(s.decode() if isinstance(s, bytes) else s))
        self.register_converter("DATETIME", lambda s: datetime.fromisoformat(s.decode() if isinstance(s, bytes) else s))
        
        # JSON converter
        self.register_converter("JSON", lambda s: json.loads(s.decode() if isinstance(s, bytes) else s))
        
        # UUID converter
        self.register_converter("UUID", lambda s: uuid.UUID(s.decode() if isinstance(s, bytes) else s))
    
    def register_adapter(self, python_type: Type, adapter: Callable[[Any], Any]):
        """Register a type adapter"""
        self._adapters[python_type] = adapter
    
    def register_converter(self, db_type: str, converter: Callable[[Any], Any]):
        """Register a type converter"""
        self._converters[db_type] = converter
    
    def adapt(self, value: Any) -> Any:
        """Adapt a Python value to database format"""
        if value is None:
            return None
        
        value_type = type(value)
        if value_type in self._adapters:
            return self._adapters[value_type](value)
        
        return value
    
    def convert(self, db_type: str, value: Any) -> Any:
        """Convert a database value to Python format"""
        if value is None:
            return None
        
        if db_type in self._converters:
            return self._converters[db_type](value)
        
        return value


# Global type registry instance
_type_registry = TypeRegistry()


def get_type_registry() -> TypeRegistry:
    """Get the global type registry"""
    return _type_registry


def register_adapter(python_type: Type, adapter: Callable[[Any], Any]):
    """Register a global type adapter"""
    _type_registry.register_adapter(python_type, adapter)


def register_converter(db_type: str, converter: Callable[[Any], Any]):
    """Register a global type converter"""
    _type_registry.register_converter(db_type, converter)

