"""ORM-specific exceptions"""


class ORMError(Exception):
    """Base exception for all ORM errors"""
    pass


class ConnectionError(ORMError):
    """Connection-related errors"""
    pass


class ModelError(ORMError):
    """Model definition or validation errors"""
    pass


class QueryError(ORMError):
    """Query building or execution errors"""
    pass


class TransactionError(ORMError):
    """Transaction-related errors"""
    pass


class MigrationError(ORMError):
    """Migration-related errors"""
    pass


class ValidationError(ORMError):
    """Data validation errors"""
    pass


class DriverError(ORMError):
    """Driver-specific errors"""
    pass

