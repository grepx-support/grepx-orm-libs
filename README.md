# ORM Library

A unified, modular ORM layer that supports multiple databases (SQLite, PostgreSQL, MongoDB) with a clean, extensible architecture.

## Features

- **Unified Interface**: Switch between databases with minimal code changes
- **Abstract Base Classes**: Clean separation between core and driver-specific code
- **Type Safety**: Full type hints throughout
- **Extensible**: Easy to add new database drivers
- **Modular Design**: Each component has a single responsibility

## Architecture

```
ormlib/
├── Core/              # Abstract base classes and interfaces
├── Drivers/           # Database-specific implementations
│   ├── sqlite/
│   ├── postgresql/
│   └── mongodb/
├── Utilities/         # Helper functions and tools
├── tests/             # Test suite
└── examples/          # Usage examples
```

## Quick Start

### SQLite Example

```python
from ormlib.Drivers import SQLiteORMConnection, SQLiteQueryBuilder
from ormlib.Core import BaseModel, model_field
from ormlib.Core.model import Field
from ormlib.Core.constants import DataType

# Define a model
class User(BaseModel):
    @classmethod
    def _get_fields(cls) -> dict[str, Field]:
        return {
            "id": model_field(DataType.INTEGER, primary_key=True, auto_increment=True),
            "name": model_field(DataType.TEXT, nullable=False),
            "email": model_field(DataType.TEXT, nullable=False, unique=True),
        }
    _table_name = "users"

# Create connection
conn = SQLiteORMConnection(":memory:")
conn.connect()

# Create table
conn.execute("""
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE
    )
""")
conn.commit()

# Use query builder
qb = SQLiteQueryBuilder(conn)

# Create
user = User(name="Alice", email="alice@example.com")
qb.create(user)

# Query
query = qb.query(User)
users = query.where(email="alice@example.com").all()

# Update
user.name = "Alice Smith"
qb.update(user)

# Delete
qb.delete(user)

conn.close()
```

## Core Components

### BaseConnection
Abstract base class for all database connections. Provides:
- Connection lifecycle management
- Transaction support
- Context manager support

### BaseModel
Abstract base class for ORM models. Features:
- Field definitions with validation
- Type conversion
- Dictionary serialization

### BaseQuery
Abstract query builder with:
- Fluent API for filtering
- Ordering and pagination
- Type-safe operations

## Database Drivers

### SQLite
- Full CRUD operations
- BLOB support
- In-memory databases
- Backup functionality

### PostgreSQL
- Full CRUD operations (pending implementation)
- LISTEN/NOTIFY support
- COPY operations
- Advanced features

### MongoDB
- Document-based operations (pending implementation)
- GridFS for BLOBs
- Flexible schema

## Utilities

### URI Parsing
```python
from ormlib.Utilities import connect_from_uri

# Connect using URI
conn = connect_from_uri("sqlite:///database.db")
conn = connect_from_uri("postgresql://user:pass@localhost/mydb")
conn = connect_from_uri("mongodb://localhost:27017/mydb")
```

### Migrations
```python
from ormlib.Utilities import Migration, MigrationManager

class CreateUsersTable(Migration):
    def up(self, connection):
        connection.execute("CREATE TABLE users ...")
    
    def down(self, connection):
        connection.execute("DROP TABLE users")

manager = MigrationManager(connection)
manager.apply_migration(CreateUsersTable("create_users", "001"))
```

## Installation

```bash
# core library
pip install ormlib

# With PostgreSQL support
pip install ormlib[postgresql]

# With MongoDB support
pip install ormlib[mongodb]

# All drivers
pip install ormlib[all]
```

## Development

The library is designed to be:
- **Modular**: Each driver is independent
- **Extensible**: Easy to add new database drivers
- **Type-safe**: Full type hints
- **Testable**: Clear separation of concerns

## License

MIT License

