from django.conf import settings
from django.db import connections
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Verify API and database connectivity."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        summary="Health check",
        responses={200: dict},
    )
    def get(self, request):
        db_ok = True
        try:
            connections["default"].cursor()
        except Exception:
            db_ok = False

        return Response(
            {
                "status": "ok" if db_ok else "degraded",
                "service": "crophive-backend",
                "database": "connected" if db_ok else "error",
                "integration_mode": settings.INTEGRATION_MODE,
            }
        )
