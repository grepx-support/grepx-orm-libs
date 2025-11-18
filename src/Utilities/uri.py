"""Database URI parsing and building"""

from typing import Dict, Optional, Any
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from enum import Enum


class DatabaseType(Enum):
    """Supported database types"""
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"
    MONGODB = "mongodb"


def parse_uri(uri: str) -> Dict[str, Any]:
    """Parse a database URI into components"""
    parsed = urlparse(uri)
    
    scheme = parsed.scheme.lower()
    
    # Remove common prefixes
    if scheme.startswith("postgres"):
        db_type = DatabaseType.POSTGRESQL
        scheme = "postgresql"
    elif scheme == "sqlite":
        db_type = DatabaseType.SQLITE
    elif scheme == "mongodb":
        db_type = DatabaseType.MONGODB
    else:
        raise ValueError(f"Unsupported database scheme: {scheme}")
    
    result = {
        "type": db_type,
        "scheme": scheme,
        "database": parsed.path.lstrip("/") if parsed.path else None,
        "host": parsed.hostname,
        "port": parsed.port,
        "username": parsed.username,
        "password": parsed.password,
        "params": parse_qs(parsed.query),
    }
    
    return result


def build_uri(
    db_type: DatabaseType | str,
    database: str,
    host: Optional[str] = None,
    port: Optional[int] = None,
    username: Optional[str] = None,
    password: Optional[str] = None,
    **params
) -> str:
    """Build a database URI from components"""
    if isinstance(db_type, str):
        db_type = DatabaseType(db_type.lower())
    
    if db_type == DatabaseType.SQLITE:
        # SQLite URIs are just file paths or :memory:
        return database
    
    scheme = db_type.value
    
    # Build netloc
    if username and password:
        netloc = f"{username}:{password}@{host or 'localhost'}"
    elif username:
        netloc = f"{username}@{host or 'localhost'}"
    else:
        netloc = host or "localhost"
    
    if port:
        netloc += f":{port}"
    
    # Build path
    path = f"/{database}"
    
    # Build query string
    query = urlencode(params) if params else ""
    
    return urlunparse((scheme, netloc, path, "", query, ""))


def get_connection_class_from_uri(uri: str):
    """Get the appropriate connection class from URI"""
    from ..drivers import (
        SQLiteORMConnection,
        PostgresORMConnection,
        MongoORMConnection,
    )
    
    parsed = parse_uri(uri)
    db_type = parsed["type"]
    
    if db_type == DatabaseType.SQLITE:
        return SQLiteORMConnection
    elif db_type == DatabaseType.POSTGRESQL:
        return PostgresORMConnection
    elif db_type == DatabaseType.MONGODB:
        return MongoORMConnection
    else:
        raise ValueError(f"Unsupported database type: {db_type}")


def connect_from_uri(uri: str, **kwargs):
    """Create a connection from a URI"""
    parsed = parse_uri(uri)
    db_type = parsed["type"]
    
    if db_type == DatabaseType.SQLITE:
        from ..drivers import SQLiteORMConnection
        return SQLiteORMConnection(parsed["database"], **kwargs)
    elif db_type == DatabaseType.POSTGRESQL:
        from ..drivers import PostgresORMConnection
        return PostgresORMConnection(
            database=parsed["database"],
            user=parsed["username"],
            password=parsed["password"],
            host=parsed["host"] or "localhost",
            port=parsed["port"] or 5432,
            **kwargs
        )
    elif db_type == DatabaseType.MONGODB:
        from ..drivers import MongoORMConnection
        return MongoORMConnection(
            database=parsed["database"],
            host=parsed["host"] or "localhost",
            port=parsed["port"] or 27017,
            username=parsed["username"],
            password=parsed["password"],
            **kwargs
        )
    else:
        raise ValueError(f"Unsupported database type: {db_type}")

