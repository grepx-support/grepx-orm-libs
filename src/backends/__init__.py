"""Database backends and registry system"""

from .base import DatabaseBackend
from .registry import (
    BackendRegistry, registry,
    register_backend, get_backend_class, list_available_backends
)
from .discovery import discover_backends

# IMPORT BACKEND MODULES - This makes the @register_backend decorators execute!
# The decorators run when the modules are imported, registering the backends
try:
    from . import sqlite
except (ImportError, ModuleNotFoundError):
    # aiosqlite not installed or import error
    pass

try:
    from . import postgresql
except (ImportError, ModuleNotFoundError):
    # asyncpg not installed or import error
    pass

try:
    from . import mongodb
except (ImportError, ModuleNotFoundError):
    # motor not installed or import error
    pass

__all__ = [
    'DatabaseBackend',
    'BackendRegistry', 'registry',
    'register_backend', 'get_backend_class', 'list_available_backends',
    'discover_backends'
]

