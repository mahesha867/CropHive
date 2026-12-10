"""Standardized API exception handler for CropHive."""
import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("crophive")


def crophive_exception_handler(exc, context):
    """Wrap DRF exceptions in a consistent error envelope without leaking internals."""
    response = exception_handler(exc, context)
    if response is not None:
        return Response(
            {
                "error": {
                    "code": response.status_code,
                    "detail": response.data,
                }
            },
            status=response.status_code,
            headers=response.headers,
        )

    logger.exception("Unhandled API exception", exc_info=exc)
    return Response(
        {
            "error": {
                "code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "detail": "An internal server error occurred.",
            }
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
