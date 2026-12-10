from pathlib import Path

from generate_dataset import generate_synthetic_demand
from train_and_evaluate import train_and_evaluate
from forecast import generate_horizon_forecasts


def test_ml_pipeline_reproducibility_and_beats_baseline(tmp_path):
    csv_path = tmp_path / "synthetic.csv"
    df = generate_synthetic_demand(seed=42)
    df.to_csv(csv_path, index=False)

    metrics = train_and_evaluate(csv_path=csv_path, holdout_weeks=12)
    assert metrics["is_synthetic_demo"] is True
    assert metrics["beats_baseline_mae"] is True
    assert metrics["model_mae"] < metrics["baseline_mae"]

    forecasts = generate_horizon_forecasts(horizons=(2, 3, 4))
    assert len(forecasts) == 15  # 5 crop-state series * 3 horizons
    for f in forecasts:
        assert f["lower_bound"] <= f["predicted_demand"] <= f["upper_bound"]
        assert f["is_synthetic_demo"] is True
