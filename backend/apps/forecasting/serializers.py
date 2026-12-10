from rest_framework import serializers

from .models import Forecast, ForecastModel


class ForecastModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ForecastModel
        fields = (
            "id",
            "version",
            "algorithm",
            "dataset_label",
            "baseline_mae",
            "model_mae",
            "model_rmse",
            "model_mape_pct",
            "beats_baseline",
            "is_synthetic_demo",
            "trained_at",
        )


class ForecastSerializer(serializers.ModelSerializer):
    model_version = serializers.CharField(source="model_record.version", read_only=True)

    class Meta:
        model = Forecast
        fields = (
            "id",
            "model_version",
            "crop_name",
            "state",
            "unit",
            "target_week",
            "horizon_weeks",
            "predicted_demand",
            "lower_bound",
            "upper_bound",
            "is_synthetic_demo",
            "created_at",
        )
