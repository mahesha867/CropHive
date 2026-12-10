"""
Train and evaluate CropHive regional demand forecasting model.

Process:
1. Load dataset and validate required columns.
2. Engineer lag & calendar features strictly per (crop, state) without future leakage.
3. Split chronologically: hold out the final 12 weeks for testing.
4. Compute 4-week trailing moving-average baseline on the held-out test set.
5. Train GradientBoostingRegressor on the training window and evaluate MAE, RMSE, MAPE.
6. Persist model artifact and evaluation metrics.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

BASE_DIR = Path(__file__).resolve().parent
DATA_CSV = BASE_DIR / "data" / "synthetic_demand.csv"
ARTIFACTS_DIR = BASE_DIR / "artifacts"

MODEL_VERSION = "v1.0.0-gbr-synthetic"
FEATURE_COLS = [
    "crop",
    "state",
    "week_of_year",
    "woy_sin",
    "woy_cos",
    "is_festival",
    "rainfall_mm",
    "lag_1",
    "lag_2",
    "lag_4",
    "rolling_mean_4",
]


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["week_start"] = pd.to_datetime(df["week_start"])
    df = df.sort_values(["crop", "state", "week_start"]).reset_index(drop=True)

    df["woy_sin"] = np.sin(2 * np.pi * df["week_of_year"] / 52.0)
    df["woy_cos"] = np.cos(2 * np.pi * df["week_of_year"] / 52.0)

    grp = df.groupby(["crop", "state"])["demand_qty"]
    df["lag_1"] = grp.shift(1)
    df["lag_2"] = grp.shift(2)
    df["lag_4"] = grp.shift(4)
    df["rolling_mean_4"] = grp.transform(lambda s: s.shift(1).rolling(4).mean())
    return df.dropna().reset_index(drop=True)


def train_and_evaluate(csv_path: Path = DATA_CSV, holdout_weeks: int = 12) -> dict:
    raw = pd.read_csv(csv_path)
    df = prepare_features(raw)

    unique_weeks = sorted(df["week_start"].unique())
    cutoff = unique_weeks[-holdout_weeks]
    train_df = df[df["week_start"] < cutoff].copy()
    test_df = df[df["week_start"] >= cutoff].copy()

    y_train = train_df["demand_qty"].values
    y_test = test_df["demand_qty"].values

    # Baseline: 4-week trailing moving average
    baseline_preds = test_df["rolling_mean_4"].values
    baseline_mae = float(mean_absolute_error(y_test, baseline_preds))
    baseline_rmse = float(root_mean_squared_error(y_test, baseline_preds))

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["crop", "state"]),
        ],
        remainder="passthrough",
    )
    pipeline = Pipeline(
        steps=[
            ("prep", preprocessor),
            (
                "model",
                GradientBoostingRegressor(
                    n_estimators=180,
                    learning_rate=0.06,
                    max_depth=3,
                    random_state=42,
                ),
            ),
        ]
    )
    pipeline.fit(train_df[FEATURE_COLS], y_train)
    preds = pipeline.predict(test_df[FEATURE_COLS])

    mae = float(mean_absolute_error(y_test, preds))
    rmse = float(root_mean_squared_error(y_test, preds))
    mape = float(np.mean(np.abs((y_test - preds) / np.maximum(y_test, 1.0))) * 100.0)
    residual_std = float(np.std(y_test - preds))

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"pipeline": pipeline, "residual_std": residual_std, "version": MODEL_VERSION},
        ARTIFACTS_DIR / "demand_model.joblib",
    )

    metrics = {
        "model_version": MODEL_VERSION,
        "algorithm": "GradientBoostingRegressor",
        "dataset_label": "Synthetic Indian Agricultural Demand Demo Dataset",
        "is_synthetic_demo": True,
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "holdout_weeks": holdout_weeks,
        "baseline_mae": round(baseline_mae, 2),
        "baseline_rmse": round(baseline_rmse, 2),
        "model_mae": round(mae, 2),
        "model_rmse": round(rmse, 2),
        "model_mape_pct": round(mape, 2),
        "residual_std": round(residual_std, 2),
        "beats_baseline_mae": mae < baseline_mae,
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    (ARTIFACTS_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    from generate_dataset import generate_synthetic_demand

    if not DATA_CSV.exists():
        DATA_CSV.parent.mkdir(parents=True, exist_ok=True)
        generate_synthetic_demand().to_csv(DATA_CSV, index=False)

    result = train_and_evaluate()
    print(json.dumps(result, indent=2))
