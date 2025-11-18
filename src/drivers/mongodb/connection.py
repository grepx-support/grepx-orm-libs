"""MongoDB connection implementation"""

from typing import Optional

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

from ...core.connection import BaseConnection
from ...core.exceptions import ConnectionError


class MongoORMConnection(BaseConnection):
    """MongoDB connection for ORM"""

    def __init__(
            self,
            database: str,
            host: str = "localhost",
            port: int = 27017,
            username: Optional[str] = None,
            password: Optional[str] = None,
            auth_source: Optional[str] = None,
            **kwargs
    ):
        super().__init__(database, **kwargs)
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.auth_source = auth_source
        self._client: Optional[MongoClient] = None
        self._db: Optional[Database] = None

    def connect(self) -> None:
        """Establish the MongoDB connection"""
        if self._client is not None:
            return

        try:
            connection_string = f"mongodb://{self.host}:{self.port}"
            if self.username and self.password:
                connection_string = f"mongodb://{self.username}:{self.password}@{self.host}:{self.port}"
                if self.auth_source:
                    connection_string += f"/?authSource={self.auth_source}"

            self._client = MongoClient(connection_string)
            self._db = self._client[self.database]
            self._closed = False
        except Exception as e:
            raise ConnectionError(f"Failed to connect to MongoDB: {e}") from e

    def close(self) -> None:
        """Close the connection"""
        if self._client is not None:
            self._client.close()
            self._client = None
            self._db = None
        self._closed = True

    def commit(self) -> None:
        """MongoDB doesn't use explicit commits (write concern handles this)"""
        pass

    def rollback(self) -> None:
        """MongoDB doesn't support rollback in the same way"""
        # MongoDB transactions require a session
        pass

    @property
    def is_connected(self) -> bool:
        """Check if connection is active"""
        if self._client is None:
            return False
        try:
            # Ping the server
            self._client.admin.command('ping')
            return True
        except:
            return False

    def get_database(self) -> Optional[Database]:
        """Get the MongoDB database object"""
        return self._db

    def get_collection(self, collection_name: str) -> Optional[Collection]:
        """Get a MongoDB collection"""
        if self._db is None:
            return None
        return self._db[collection_name]
