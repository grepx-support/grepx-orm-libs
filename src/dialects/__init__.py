"""SQL and NoSQL dialects"""

from .base import BaseDialect
from .sql import SQLDialect
from .nosql import NoSQLDialect

__all__ = [
    'BaseDialect',
    'SQLDialect',
    'NoSQLDialect'
]

