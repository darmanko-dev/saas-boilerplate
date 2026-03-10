"""
Custom exception handler — uniform error responses.
"""

from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    """Wrap DRF exceptions in uniform format."""
    response = exception_handler(exc, context)

    if response is not None:
        errors = response.data
        if isinstance(errors, list):
            errors = {"detail": errors}

        message = "Validation error"
        if "detail" in errors:
            message = str(errors["detail"])

        response.data = {
            "success": False,
            "data": None,
            "message": message,
            "errors": errors,
        }

    return response


class BusinessLogicError(APIException):
    """Raise in services for business rule violations."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "A business logic error occurred."
    default_code = "business_error"
