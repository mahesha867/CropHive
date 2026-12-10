"""Generate 2–4 week ahead demand forecasts using the trained ML artifact."""
from datetime import timedelta
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_CSV = BASE_DIR / "data" / "synthetic_demand.csv"
MODEL_PATH = BASE_DIR / "artifacts" / "demand_model.joblib"


def generate_horizon_forecasts(horizons: tuple[int, ...] = (2, 3, 4)) -> list[dict]:
    bundle = joblib.load(MODEL_PATH)
    pipeline = bundle["pipeline"]
    residual_std = float(bundle["residual_std"])
    version = bundle["version"]

    df = pd.read_csv(DATA_CSV)
    df["week_start"] = pd.to_datetime(df["week_start"])
    df = df.sort_values(["crop", "state", "week_start"])

    forecasts: list[dict] = []
    for (crop, state), grp in df.groupby(["crop", "state"]):
        history = list(grp["demand_qty"].tail(4).values)
        last_date = grp["week_start"].max()
        unit = str(grp["unit"].iloc[-1])

        # Iterative step-by-step prediction up to max(horizons)
        max_h = max(horizons)
        for h in range(1, max_h + 1):
            target_date = last_date + timedelta(weeks=h)
            woy = int(target_date.isocalendar().week)
            is_festival = 1 if woy in (2, 3, 43, 44, 45) else 0
            rainfall = float(grp["rainfall_mm"].tail(4).mean())

            row = pd.DataFrame(
                [
                    {
                        "crop": crop,
                        "state": state,
                        "week_of_year": woy,
                        "woy_sin": float(np.sin(2 * np.pi * woy / 52.0)),
                        "woy_cos": float(np.cos(2 * np.pi * woy / 52.0)),
                        "is_festival": is_festival,
                        "rainfall_mm": rainfall,
                        "lag_1": history[-1],
                        "lag_2": history[-2],
                        "lag_4": history[-4],
                        "rolling_mean_4": float(np.mean(history[-4:])),
                    }
                ]
            )
            pred = max(0.0, float(pipeline.predict(row)[0]))
            history.append(pred)

            if h in horizons:
                margin = 1.28 * residual_std * np.sqrt(h / 2.0)
                forecasts.append(
                    {
                        "crop": crop,
                        "state": state,
                        "unit": unit,
                        "target_week": target_date.strftime("%Y-%m-%d"),
                        "horizon_weeks": h,
                        "predicted_demand": round(pred, 2),
                        "lower_bound": round(max(0.0, pred - margin), 2),
                        "upper_bound": round(pred + margin, 2),
                        "model_version": version,
                        "is_synthetic_demo": True,
                    }
                )
    return forecasts
