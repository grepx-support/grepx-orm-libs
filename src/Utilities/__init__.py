"""Utility modules for ORM"""

from .uri import (
    parse_uri,
    build_uri,
    connect_from_uri,
    get_connection_class_from_uri,
    DatabaseType,
)
from .migration import Migration, MigrationManager
from .utils import (
    get_model_fields,
    camel_to_snake,
    snake_to_camel,
    pluralize,
    get_table_name_from_class,
    validate_model_instance,
)
from .cli import main as cli_main

__all__ = [
    # URI
    "parse_uri",
    "build_uri",
    "connect_from_uri",
    "get_connection_class_from_uri",
    "DatabaseType",
    # Migration
    "Migration",
    "MigrationManager",
    # Utils
    "get_model_fields",
    "camel_to_snake",
    "snake_to_camel",
    "pluralize",
    "get_table_name_from_class",
    "validate_model_instance",
    # CLI
    "cli_main",
]

