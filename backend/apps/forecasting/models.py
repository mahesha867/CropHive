from django.db import models

from apps.core.models import TimeStampedModel


class ForecastModel(TimeStampedModel):
    version = models.CharField(max_length=64, unique=True)
    algorithm = models.CharField(max_length=80)
    dataset_label = models.CharField(max_length=160)
    baseline_mae = models.FloatField()
    model_mae = models.FloatField()
    model_rmse = models.FloatField()
    model_mape_pct = models.FloatField()
    beats_baseline = models.BooleanField(default=False)
    is_synthetic_demo = models.BooleanField(default=True)
    trained_at = models.DateTimeField()

    class Meta:
        ordering = ["-trained_at"]

    def __str__(self) -> str:
        return f"{self.version} (MAE={self.model_mae})"


class Forecast(TimeStampedModel):
    model_record = models.ForeignKey(
        ForecastModel, on_delete=models.CASCADE, related_name="forecasts"
    )
    crop_name = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    unit = models.CharField(max_length=20)
    target_week = models.DateField(db_index=True)
    horizon_weeks = models.PositiveIntegerField()
    predicted_demand = models.DecimalField(max_digits=14, decimal_places=2)
    lower_bound = models.DecimalField(max_digits=14, decimal_places=2)
    upper_bound = models.DecimalField(max_digits=14, decimal_places=2)
    is_synthetic_demo = models.BooleanField(default=True)

    class Meta:
        ordering = ["crop_name", "state", "horizon_weeks"]
