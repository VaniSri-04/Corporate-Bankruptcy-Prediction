
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data" / "polish" / "processed"
SAMPLE_DIR = ROOT / "data" / "polish" / "samples"

SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

print("STEP 1: Loading test data and saved scaler...")

X_test = joblib.load(DATA_DIR / "X_test.pkl")
y_test = np.asarray(joblib.load(DATA_DIR / "y_test.pkl"))
features = joblib.load(DATA_DIR / "feature_columns.pkl")
scaler = joblib.load(DATA_DIR / "scaler.pkl")

print("Test records:", len(X_test))
print("Features:", len(features))

print("\nSTEP 2: Selecting 3 test records...")

non_bankrupt = np.where(y_test == 0)[0]
bankrupt = np.where(y_test == 1)[0]

rng = np.random.default_rng(42)

selected_indices = np.concatenate([
    rng.choice(non_bankrupt, size=2, replace=False),
    rng.choice(bankrupt, size=1, replace=False)
])

sample_ids = ["SAMPLE_01", "SAMPLE_02", "SAMPLE_03"]

print("\nSTEP 3: Preparing scaled sample data...")

scaled_samples = pd.DataFrame(
    X_test[selected_indices],
    columns=features
)

scaled_samples.insert(0, "sample_id", sample_ids)

print("\nSTEP 4: Reconstructing raw-format values...")

raw_values = scaler.inverse_transform(
    X_test[selected_indices]
)

raw_samples = pd.DataFrame(
    raw_values,
    columns=features
)

raw_samples.insert(0, "sample_id", sample_ids)

print("\nSTEP 5: Saving sample files...")

scaled_samples.to_csv(
    SAMPLE_DIR / "sample_test_data.csv",
    index=False
)

raw_samples.to_csv(
    SAMPLE_DIR / "sample_upload_raw_data.csv",
    index=False
)

actual_labels = pd.DataFrame({
    "sample_id": sample_ids,
    "actual_class": y_test[selected_indices]
})

actual_labels.to_csv(
    SAMPLE_DIR / "sample_actual_labels.csv",
    index=False
)

print("\nSAMPLE DETAILS")
print("Scaled sample shape:", scaled_samples.shape)
print("Raw upload shape:", raw_samples.shape)

print("\nActual class distribution:")
print(actual_labels["actual_class"].value_counts().sort_index())

print("\nSaved files:")
print(SAMPLE_DIR / "sample_test_data.csv")
print(SAMPLE_DIR / "sample_upload_raw_data.csv")
print(SAMPLE_DIR / "sample_actual_labels.csv")

print("\nSUCCESS: Raw upload sample prepared.")
