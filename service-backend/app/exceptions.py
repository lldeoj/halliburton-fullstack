from fastapi import HTTPException, status
from typing import Optional


class ApplicationException(Exception):
    """Base application exception with standard error format"""
    def __init__(self, code: str, message: str, details: Optional[str] = None, http_status: int = 400):
        self.code = code
        self.message = message
        self.details = details
        self.http_status = http_status
        super().__init__(self.message)

    def to_dict(self):
        return {
            "code": self.code,
            "message": self.message,
            "details": self.details,
        }


class UniqueConstraintViolation(ApplicationException):
    """Raised when unique constraint is violated"""
    def __init__(self, table: str = "unknown", keys: str = "unknown"):
        super().__init__(
            code="UNIQUE_CONSTRAINT_VIOLATION",
            message="A record with these values already exists",
            details=f"Duplicate key in {table}: {keys}",
            http_status=status.HTTP_409_CONFLICT,
        )


class RecordNotFound(ApplicationException):
    """Raised when a record is not found"""
    def __init__(self, entity: str = "Record", entity_id: Optional[int] = None):
        message = f"{entity} not found"
        if entity_id:
            message += f" (ID: {entity_id})"
        super().__init__(
            code="NOT_FOUND",
            message=message,
            http_status=status.HTTP_404_NOT_FOUND,
        )


class ValidationError(ApplicationException):
    """Raised when validation fails"""
    def __init__(self, message: str, details: Optional[str] = None):
        super().__init__(
            code="VALIDATION_ERROR",
            message=message,
            details=details,
            http_status=status.HTTP_400_BAD_REQUEST,
        )


class PromotionRuleViolation(ApplicationException):
    """Raised when promotion rules are violated"""
    def __init__(self, message: str):
        super().__init__(
            code="PROMOTION_RULE_VIOLATION",
            message=message,
            http_status=status.HTTP_400_BAD_REQUEST,
        )


class AlreadyDeployed(ApplicationException):
    """Raised when trying to promote an already deployed release"""
    def __init__(self):
        super().__init__(
            code="ALREADY_DEPLOYED",
            message="Release is already deployed",
            http_status=status.HTTP_400_BAD_REQUEST,
        )


class OptimisticLockError(ApplicationException):
    """Raised when optimistic lock conflict occurs"""
    def __init__(self):
        super().__init__(
            code="CONFLICT",
            message="Version conflict: resource was modified by another request",
            http_status=status.HTTP_409_CONFLICT,
        )
