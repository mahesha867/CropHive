import json
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.users.permissions import IsAdminRole

from .models import Forecast, ForecastModel
from .serializers import ForecastModelSerializer, ForecastSerializer


class ForecastViewSet(viewsets.ReadOnlyModelViewSet):
    """Serve 2-4 week regional crop demand forecasts and model evaluation metrics."""

    queryset = Forecast.objects.select_related("model_record").all()
    serializer_class = ForecastSerializer
    permission_classes = [AllowAny]
    filterset_fields = ["crop_name", "state", "horizon_weeks"]

    @action(detail=False, methods=["get"], url_path="models")
    def model_metrics(self, request):
        latest = ForecastModel.objects.first()
        if not latest:
            return Response({"detail": "No trained forecast model loaded."}, status=status.HTTP_404_NOT_FOUND)
        return Response(ForecastModelSerializer(latest).data)

    @action(detail=False, methods=["post"], url_path="refresh", permission_classes=[IsAdminRole])
    @transaction.atomic
    def refresh_forecasts(self, request):
        ml_dir = Path(settings.REPO_ROOT) / "ml"
        metrics_path = ml_dir / "artifacts" / "metrics.json"
        if not metrics_path.exists():
            return Response(
                {"detail": "ML artifacts not found. Run ml/train_and_evaluate.py first."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        metrics = json.loads(metrics_path.read_text())
        model_rec, _ = ForecastModel.objects.update_or_create(
            version=metrics["model_version"],
            defaults={
                "algorithm": metrics["algorithm"],
                "dataset_label": metrics["dataset_label"],
                "baseline_mae": metrics["baseline_mae"],
                "model_mae": metrics["model_mae"],
                "model_rmse": metrics["model_rmse"],
                "model_mape_pct": metrics["model_mape_pct"],
                "beats_baseline": metrics["beats_baseline_mae"],
                "is_synthetic_demo": metrics["is_synthetic_demo"],
                "trained_at": datetime.fromisoformat(metrics["trained_at"]),
            },
        )

        if str(ml_dir) not in sys.path:
            sys.path.insert(0, str(ml_dir))
        from forecast import generate_horizon_forecasts

        items = generate_horizon_forecasts(horizons=(2, 3, 4))
        Forecast.objects.filter(model_record=model_rec).delete()
        created = []
        for item in items:
            created.append(
                Forecast.objects.create(
                    model_record=model_rec,
                    crop_name=item["crop"],
                    state=item["state"],
                    unit=item["unit"],
                    target_week=item["target_week"],
                    horizon_weeks=item["horizon_weeks"],
                    predicted_demand=Decimal(str(item["predicted_demand"])),
                    lower_bound=Decimal(str(item["lower_bound"])),
                    upper_bound=Decimal(str(item["upper_bound"])),
                    is_synthetic_demo=item["is_synthetic_demo"],
                )
            )
        return Response(
            {
                "model": ForecastModelSerializer(model_rec).data,
                "forecasts_generated": len(created),
            },
            status=status.HTTP_201_CREATED,
        )
