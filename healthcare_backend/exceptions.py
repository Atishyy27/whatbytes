import logging
from django.db import IntegrityError
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError, AuthenticationFailed, PermissionDenied, NotAuthenticated

logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    """
    Global exception handler mapping all exceptions to a consistent API response format.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is None:
        if isinstance(exc, IntegrityError):
            logger.error(f"Integrity Error: {exc}", exc_info=True)
            formatted_data = {
                "success": False,
                "message": "Database Integrity Error",
                "errors": {"detail": "A record with these details already exists or violates a constraint."}
            }
            return Response(formatted_data, status=status.HTTP_400_BAD_REQUEST)

        # Unhandled Python Exception (Unexpected Server Error)
        logger.error(f"Unhandled Exception: {exc}", exc_info=True)
        
        message = "An unexpected server error occurred."
        errors = {"detail": str(exc)} # Consider obscuring this detail if not DEBUG
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        
        formatted_data = {
            "success": False,
            "message": message,
            "errors": errors
        }
        return Response(formatted_data, status=status_code)

    # DRF handled exceptions
    status_code = response.status_code
    errors = {}
    
    if isinstance(exc, ValidationError):
        message = "Validation Error"
        if isinstance(exc.detail, dict):
            errors = exc.detail
        else:
            errors = {"detail": exc.detail}
            
    elif isinstance(exc, (AuthenticationFailed, NotAuthenticated)):
        message = "Authentication Failed"
        if hasattr(exc, 'detail'):
            errors = {"detail": str(exc.detail)}
            if isinstance(response.data, dict) and 'code' in response.data:
                errors['code'] = response.data['code']
                
    elif isinstance(exc, PermissionDenied):
        message = "Permission Denied"
        if hasattr(exc, 'detail'):
            errors = {"detail": str(exc.detail)}
            
    else:
        # Fallback for other DRF exceptions (MethodNotAllowed, NotFound, Throttled)
        message = "An error occurred."
        if hasattr(exc, 'detail'):
            errors = {"detail": str(exc.detail)}
        elif isinstance(response.data, dict):
            errors = response.data
        else:
            errors = {"detail": str(response.data)}

    # Construct the consistent API response
    formatted_data = {
        "success": False,
        "message": message,
        "errors": errors
    }

    response.data = formatted_data
    return response
