"""Common utility functions"""

from typing import Any, Dict, List, Type
import inspect


def get_model_fields(model_class: Type) -> Dict[str, Any]:
    """Get all fields from a model class"""
    if hasattr(model_class, '_get_fields'):
        return model_class._get_fields()
    return {}


def camel_to_snake(name: str) -> str:
    """Convert CamelCase to snake_case"""
    import re
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()


def snake_to_camel(name: str) -> str:
    """Convert snake_case to CamelCase"""
    components = name.split('_')
    return ''.join(x.title() for x in components)


def pluralize(word: str) -> str:
    """Simple pluralization (basic rules)"""
    if word.endswith('y'):
        return word[:-1] + 'ies'
    elif word.endswith('s') or word.endswith('x') or word.endswith('z'):
        return word + 'es'
    elif word.endswith('f'):
        return word[:-1] + 'ves'
    elif word.endswith('fe'):
        return word[:-2] + 'ves'
    else:
        return word + 's'


def get_table_name_from_class(cls: Type) -> str:
    """Get table name from model class"""
    if hasattr(cls, '_table_name') and cls._table_name:
        return cls._table_name
    return pluralize(camel_to_snake(cls.__name__))


def validate_model_instance(instance: Any) -> None:
    """Validate a model instance"""
    if not isinstance(instance, type):
        # It's an instance, get its class
        cls = type(instance)
    else:
        cls = instance
    
    if not issubclass(cls, type):
        # Check if it's a BaseModel subclass
        from ..core.model import BaseModel
        if not issubclass(cls, BaseModel):
            raise TypeError(f"{cls} is not a BaseModel subclass")

