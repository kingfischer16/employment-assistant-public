"""
Custom exception classes for standardized error handling.
Provides consistent HTTP responses and better error categorization.
"""

from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base application exception with consistent error formatting"""
    
    def __init__(self, message: str, status_code: int = 500, details: str = None):
        detail = {"message": message}
        if details:
            detail["details"] = details
        super().__init__(status_code=status_code, detail=detail)


class ValidationError(AppException):
    """Input validation errors (400)"""
    
    def __init__(self, message: str, field: str = None):
        details = f"Field: {field}" if field else None
        super().__init__(message, status.HTTP_400_BAD_REQUEST, details)


class AuthenticationError(AppException):
    """Authentication related errors (401)"""
    
    def __init__(self, message: str = "Authentication required"):
        super().__init__(message, status.HTTP_401_UNAUTHORIZED)


class AuthorizationError(AppException):
    """Authorization/permission errors (403)"""
    
    def __init__(self, message: str = "Access denied"):
        super().__init__(message, status.HTTP_403_FORBIDDEN)


class NotFoundError(AppException):
    """Resource not found errors (404)"""
    
    def __init__(self, resource: str, resource_id: str = None):
        message = f"{resource} not found"
        if resource_id:
            message += f" (ID: {resource_id})"
        super().__init__(message, status.HTTP_404_NOT_FOUND)


class ConflictError(AppException):
    """Resource conflict errors (409)"""
    
    def __init__(self, message: str, resource: str = None):
        details = f"Resource: {resource}" if resource else None
        super().__init__(message, status.HTTP_409_CONFLICT, details)


class TokenError(AppException):
    """Token-related errors (402 Payment Required)"""
    
    def __init__(self, message: str, current_balance: int = None):
        details = f"Current balance: {current_balance}" if current_balance is not None else None
        super().__init__(message, status.HTTP_402_PAYMENT_REQUIRED, details)


class ServiceUnavailableError(AppException):
    """External service unavailable (503)"""
    
    def __init__(self, service_name: str, message: str = None):
        default_message = f"{service_name} service is currently unavailable"
        final_message = message or default_message
        super().__init__(final_message, status.HTTP_503_SERVICE_UNAVAILABLE)


class DatabaseError(AppException):
    """Database operation errors (500)"""
    
    def __init__(self, operation: str, message: str = None):
        default_message = f"Database {operation} failed"
        final_message = message or default_message
        super().__init__(final_message, status.HTTP_500_INTERNAL_SERVER_ERROR)