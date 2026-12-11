
from pathlib import Path

import joblib
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent

SAMPLE_DIR = ROOT / "data" / "polish" / "samples"
MODEL_DIR = ROOT / "models"

print("STEP 1: Loading model and threshold...")

model = joblib.load(MODEL_DIR / "xgboost_final.pkl")
threshold = joblib.load(MODEL_DIR / "xgboost_threshold.pkl")
features = joblib.load(
    ROOT / "data" / "polish" / "processed" / "feature_columns.pkl"
)

print("Model:", type(model).__name__)
print("Threshold:", threshold)

print("\nSTEP 2: Loading sample data...")

df = pd.read_csv(SAMPLE_DIR / "sample_test_data.csv")

sample_ids = df["sample_id"]
X_sample = df[features]

print("Sample records:", len(X_sample))
print("Features:", len(features))

print("\nSTEP 3: Generating predictions...")

probabilities = model.predict_proba(X_sample)[:, 1]

predictions = (probabilities >= threshold).astype(int)

results = pd.DataFrame({
    "sample_id": sample_ids,
    "bankruptcy_probability": probabilities,
    "predicted_class": predictions,
})

results["risk_status"] = results["predicted_class"].map({
    0: "Lower Predicted Risk",
    1: "Potential Bankruptcy Risk"
})

print("\nPREDICTION RESULTS")
print("=" * 55)
print(results.to_string(index=False))

print("\nSTEP 4: Saving results...")

output_path = SAMPLE_DIR / "sample_prediction_results.csv"
results.to_csv(output_path, index=False)

print("\nSaved:", output_path)
print("\nSUCCESS: Sample predictions completed.")
