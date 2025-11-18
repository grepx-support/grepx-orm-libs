"""MongoDB-specific utilities"""

from typing import BinaryIO, Optional
from gridfs import GridFS
from bson import ObjectId

from .connection import MongoORMConnection
from ...core.exceptions import DriverError


class GridFSHandler:
    """Handler for MongoDB GridFS (BLOB storage)"""
    
    def __init__(self, connection: MongoORMConnection, collection: str = "fs"):
        self.connection = connection
        self.collection = collection
        self._gridfs: Optional[GridFS] = None
    
    def _get_gridfs(self) -> GridFS:
        """Get or create GridFS instance"""
        if self._gridfs is None:
            db = self.connection.get_database()
            if db is None:
                raise DriverError("Connection is not active")
            self._gridfs = GridFS(db, collection=self.collection)
        return self._gridfs
    
    def put(self, data: bytes, filename: Optional[str] = None, **kwargs) -> ObjectId:
        """Store data in GridFS"""
        gridfs = self._get_gridfs()
        return gridfs.put(data, filename=filename, **kwargs)
    
    def get(self, file_id: ObjectId) -> BinaryIO:
        """Retrieve data from GridFS"""
        gridfs = self._get_gridfs()
        return gridfs.get(file_id)
    
    def delete(self, file_id: ObjectId) -> None:
        """Delete data from GridFS"""
        gridfs = self._get_gridfs()
        gridfs.delete(file_id)
    
    def exists(self, file_id: ObjectId) -> bool:
        """Check if file exists in GridFS"""
        gridfs = self._get_gridfs()
        return gridfs.exists(file_id)

