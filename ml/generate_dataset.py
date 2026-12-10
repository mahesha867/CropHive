"""
Generate a clearly labelled SYNTHETIC demonstration dataset for regional crop demand.

Each row represents weekly regional demand (kg or quintal) across 3 years (156 weeks)
with seasonal harmonics, festival spikes (Pongal, Diwali), and rainfall variation.
This dataset is strictly for demonstration until live historical order/mandi data
is available.
"""
from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_CSV = DATA_DIR / "synthetic_demand.csv"


def generate_synthetic_demand(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    weeks = pd.date_range(start="2024-01-01", periods=156, freq="W-MON")

    series_specs = [
        ("Tomato", "Tamil Nadu", "kg", 18000.0, 3500.0),
        ("Onion", "Maharashtra", "kg", 26000.0, 4200.0),
        ("Paddy (Ponni)", "Tamil Nadu", "quintal", 1200.0, 320.0),
        ("Tomato", "Maharashtra", "kg", 22000.0, 3800.0),
        ("Onion", "Punjab", "kg", 14000.0, 2500.0),
    ]

    rows = []
    for crop, state, unit, base, amp in series_specs:
        for idx, dt in enumerate(weeks):
            woy = int(dt.isocalendar().week)
            seasonal = amp * np.sin(2 * np.pi * woy / 52.0)
            # Festival weeks: Pongal (~week 2-3), Diwali (~week 43-45)
            is_festival = 1 if woy in (2, 3, 43, 44, 45) else 0
            festival_boost = base * 0.18 * is_festival
            rainfall_mm = max(0.0, 45.0 + 40.0 * np.sin(2 * np.pi * (woy - 24) / 52.0) + rng.normal(0, 12))
            trend = base * 0.0015 * idx
            noise = rng.normal(0, base * 0.04)
            demand = max(100.0, base + seasonal + festival_boost + trend + noise)

            rows.append(
                {
                    "week_start": dt.strftime("%Y-%m-%d"),
                    "crop": crop,
                    "state": state,
                    "unit": unit,
                    "week_of_year": woy,
                    "is_festival": is_festival,
                    "rainfall_mm": round(rainfall_mm, 2),
                    "demand_qty": round(demand, 2),
                    "is_synthetic_demo": True,
                }
            )

    return pd.DataFrame(rows)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_synthetic_demand()
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"Generated {len(df)} synthetic rows -> {OUTPUT_CSV}")
