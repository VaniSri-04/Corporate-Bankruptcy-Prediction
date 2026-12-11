
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_DIR = ROOT / "data" / "polish" / "samples"

predictions = pd.read_csv(
    SAMPLE_DIR / "sample_prediction_results.csv"
)

actual = pd.read_csv(
    SAMPLE_DIR / "sample_actual_labels.csv"
)

results = predictions.merge(
    actual,
    on="sample_id",
    how="inner"
)

results["actual_status"] = results["actual_class"].map({
    0: "Non-bankrupt",
    1: "Bankrupt"
})

results["prediction_result"] = (
    results["predicted_class"] == results["actual_class"]
).map({
    True: "Correct",
    False: "Incorrect"
})

print("\nSAMPLE PREDICTION EVALUATION")
print("=" * 65)

print(results[[
    "sample_id",
    "actual_status",
    "predicted_class",
    "risk_status",
    "prediction_result"
]].to_string(index=False))

correct = (
    results["predicted_class"] == results["actual_class"]
).sum()

total = len(results)

print("\nCorrect predictions:", correct)
print("Total samples:", total)
print("Sample accuracy:", round(correct / total * 100, 2), "%")

output_path = SAMPLE_DIR / "sample_evaluation_results.csv"
results.to_csv(output_path, index=False)

print("\nSaved:", output_path)
print("\nSUCCESS: Sample evaluation completed.")
