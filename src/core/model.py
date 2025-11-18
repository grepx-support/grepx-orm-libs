"""Base model and field classes"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from .exceptions import ModelError, ValidationError


@dataclass
class Field:
    """Field definition for model attributes"""

    db_type: str
    primary_key: bool = False
    nullable: bool = True
    default: Any = None
    unique: bool = False
    index: bool = False
    auto_increment: bool = False
    foreign_key: Optional[str] = None  # "Table.column"
    validator: Optional[callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def validate(self, value: Any) -> None:
        """Validate field value"""
        if value is None:
            if not self.nullable:
                raise ValidationError(f"Field cannot be None (nullable=False)")
            return

        if self.validator:
            try:
                self.validator(value)
            except Exception as e:
                raise ValidationError(f"Validation failed: {e}")


class BaseModel(ABC):
    """Abstract base class for ORM models"""

    _table_name: Optional[str] = None
    _fields: Dict[str, Field] = {}
    _primary_key: Optional[str] = None

    def __init__(self, **kwargs):
        """Initialize model instance with field values"""
        self._set_fields(kwargs)
        self._validate()

    @classmethod
    def _get_table_name(cls) -> str:
        """Get table name (defaults to class name lowercase)"""
        if cls._table_name:
            return cls._table_name
        return cls.__name__.lower()

    @classmethod
    @abstractmethod
    def _get_fields(cls) -> Dict[str, Field]:
        """Get field definitions for this model"""
        pass

    def _set_fields(self, data: Dict[str, Any]) -> None:
        """Set field values from dictionary"""
        fields = self._get_fields()
        for field_name, field_def in fields.items():
            if field_name in data:
                value = data[field_name]
                field_def.validate(value)
                setattr(self, field_name, value)
            elif field_def.default is not None:
                default = field_def.default() if callable(field_def.default) else field_def.default
                setattr(self, field_name, default)
            elif not field_def.nullable:
                raise ModelError(f"Required field '{field_name}' not provided")
            else:
                setattr(self, field_name, None)

    def _validate(self) -> None:
        """Validate all fields"""
        fields = self._get_fields()
        for field_name, field_def in fields.items():
            value = getattr(self, field_name, None)
            field_def.validate(value)

    def to_dict(self) -> Dict[str, Any]:
        """Convert model instance to dictionary"""
        fields = self._get_fields()
        return {name: getattr(self, name, None) for name in fields.keys()}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaseModel':
        """Create model instance from dictionary"""
        return cls(**data)

    def __repr__(self) -> str:
        """String representation"""
        fields = self._get_fields()
        attrs = ", ".join(f"{k}={getattr(self, k, None)!r}" for k in fields.keys())
        return f"{self.__class__.__name__}({attrs})"


class ModelMeta(type):
    """Metaclass for automatic field discovery"""

    def __new__(mcs, name, bases, namespace, **kwargs):
        cls = super().__new__(mcs, name, bases, namespace)

        # Collect fields from class attributes
        fields = {}
        for key, value in namespace.items():
            if isinstance(value, Field):
                fields[key] = value
                if value.primary_key:
                    cls._primary_key = key

        cls._fields = fields
        return cls


def model_field(
        db_type: str,
        primary_key: bool = False,
        nullable: bool = True,
        default: Any = None,
        unique: bool = False,
        index: bool = False,
        auto_increment: bool = False,
        foreign_key: Optional[str] = None,
        validator: Optional[callable] = None,
        **metadata
) -> Field:
    """Helper function to create a Field"""
    return Field(
        db_type=db_type,
        primary_key=primary_key,
        nullable=nullable,
        default=default,
        unique=unique,
        index=index,
        auto_increment=auto_increment,
        foreign_key=foreign_key,
        validator=validator,
        metadata=metadata
    )
