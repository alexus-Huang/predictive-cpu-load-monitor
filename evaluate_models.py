"""
Re-run the CPU-load forecasting experiments on one telemetry session,
using a chronological train/test split (no shuffling) and real baselines.

Usage (from the repo root, after running logger.py to create data/telemetry.csv):
    python evaluate_models.py

Prints one table you can copy into the README and use for your resume numbers.
"""
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

N = 10          # forecast horizon in rows (~10 seconds at ~1 row/sec)
TRAIN_FRAC = 0.75

df = pd.read_csv("data/telemetry.csv")

# Features (these only look backward in time)
df["cpu_rolling_avg"] = df["cpu_percent"].rolling(window=5).mean()
df["cpu_trend"] = df["cpu_percent"].diff()
df["read_bytes_delta"] = df["read_bytes"].diff()
df["write_bytes_delta"] = df["write_bytes"].diff()

# Target: CPU load N rows ahead
df["target_cpu"] = df["cpu_percent"].shift(-N)
df = df.dropna().reset_index(drop=True)

# Chronological split: first 75% of the session trains, last 25% tests
split = int(len(df) * TRAIN_FRAC)
train, test = df.iloc[:split], df.iloc[split:]
y_train, y_test = train["target_cpu"], test["target_cpu"]

RAW = ["cpu_percent", "ram_percent"]
ENGINEERED = RAW + ["cpu_rolling_avg", "cpu_trend"]
WITH_DISK = ENGINEERED + ["read_bytes_delta", "write_bytes_delta"]


def mae(model, cols):
    model.fit(train[cols], y_train)
    return mean_absolute_error(y_test, model.predict(test[cols]))


results = [
    ("Mean-predictor baseline", mean_absolute_error(
        y_test, DummyRegressor(strategy="mean").fit(train[RAW], y_train).predict(test[RAW]))),
    ("Persistence baseline (CPU stays the same)", mean_absolute_error(
        y_test, test["cpu_percent"])),
    ("Linear Regression, raw features", mae(LinearRegression(), RAW)),
    ("Random Forest, raw features", mae(RandomForestRegressor(n_estimators=100, random_state=8), RAW)),
    ("Linear Regression + rolling avg/trend", mae(LinearRegression(), ENGINEERED)),
    ("Linear Regression + rolling avg/trend + disk I/O", mae(LinearRegression(), WITH_DISK)),
]

print(f"\nRows: {len(df)} (train {len(train)}, test {len(test)})")
print(f"cpu_percent std (full session): {df['cpu_percent'].std():.2f}\n")
print(f"{'Approach':<52} MAE")
print("-" * 60)
for name, value in results:
    print(f"{name:<52} {value:.2f}")