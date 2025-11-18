"""SQLite ORM example"""
from src.core.constants import DataType
from src.core.model import BaseModel, Field, model_field
from src.drivers.sqlite import SQLiteORMConnection, SQLiteQueryBuilder


# Define a model
class User(BaseModel):
    """User model"""

    @classmethod
    def _get_fields(cls) -> dict[str, Field]:
        return {
            "id": model_field(DataType.INTEGER, primary_key=True, auto_increment=True),
            "name": model_field(DataType.TEXT, nullable=False),
            "email": model_field(DataType.TEXT, nullable=False, unique=True),
            "age": model_field(DataType.INTEGER, nullable=True),
        }

    _table_name = "users"


def main():
    # Create connection
    conn = SQLiteORMConnection(":memory:")
    conn.connect()

    # Create table
    conn.execute("""
                 CREATE TABLE users
                 (
                     id    INTEGER PRIMARY KEY AUTOINCREMENT,
                     name  TEXT NOT NULL,
                     email TEXT NOT NULL UNIQUE,
                     age   INTEGER
                 )
                 """)
    conn.commit()

    # Create query builder
    qb = SQLiteQueryBuilder(conn)

    # Create a user
    user1 = User(name="Alice", email="alice@example.com", age=30)
    qb.create(user1)
    print(f"Created user: {user1}")

    # Query users
    query = qb.query(User)
    users = query.where(email="alice@example.com").all()
    print(f"Found users: {users}")

    # Update user
    user1.age = 31
    qb.update(user1)
    print(f"Updated user: {user1}")

    # Query with filter
    young_users = query.filter("age", "<", 35).all()
    print(f"Young users: {young_users}")

    # Delete user
    qb.delete(user1)
    print("Deleted user")

    conn.close()


if __name__ == "__main__":
    main()
